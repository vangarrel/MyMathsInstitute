#!/usr/bin/env python3
"""Download or ingest an arXiv source archive, safely extract it, and update the manifest."""

from __future__ import annotations

import argparse
import gzip
import io
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath
from typing import BinaryIO

from _common import (
    DiscoveryProofsError,
    atomic_write_text,
    load_problem_state,
    read_json,
    relative_posix,
    sha256_file,
    slugify,
    utc_now,
    write_json,
)

MODERN_ID = re.compile(r"^\d{4}\.\d{4,5}(?:v\d+)?$")
LEGACY_ID = re.compile(r"^[A-Za-z][A-Za-z0-9.\-]*(?:\.[A-Za-z0-9.\-]+)?/\d{7}(?:v\d+)?$")
MAX_DOWNLOAD = 300 * 1024 * 1024
MAX_EXTRACTED = 800 * 1024 * 1024
MAX_FILES = 20000


def canonicalize_arxiv_id(value: str) -> str:
    value = value.strip()
    value = re.sub(r"^https?://(?:export\.)?arxiv\.org/(?:abs|pdf|e-print)/", "", value)
    value = re.sub(r"^arXiv:", "", value, flags=re.IGNORECASE)
    value = value.removesuffix(".pdf")
    if not (MODERN_ID.fullmatch(value) or LEGACY_ID.fullmatch(value)):
        raise DiscoveryProofsError(f"unsupported or invalid arXiv identifier: {value}")
    return value


def safe_member_path(name: str) -> PurePosixPath:
    normalized = name.replace("\\", "/")
    path = PurePosixPath(normalized)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise DiscoveryProofsError(f"unsafe archive member path: {name!r}")
    return path


def ensure_limits(count: int, total: int) -> None:
    if count > MAX_FILES:
        raise DiscoveryProofsError(f"archive exceeds file-count limit ({MAX_FILES})")
    if total > MAX_EXTRACTED:
        raise DiscoveryProofsError("archive exceeds extracted-size limit")


def extract_zip(archive: Path, destination: Path) -> list[Path]:
    extracted: list[Path] = []
    total = 0
    with zipfile.ZipFile(archive) as zf:
        infos = zf.infolist()
        for index, info in enumerate(infos, 1):
            ensure_limits(index, total)
            path = safe_member_path(info.filename)
            target = destination.joinpath(*path.parts)
            if info.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            # Reject Unix symlinks encoded in external attributes.
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise DiscoveryProofsError(f"symlink not allowed in source archive: {info.filename}")
            total += info.file_size
            ensure_limits(index, total)
            target.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as source, target.open("wb") as sink:
                shutil.copyfileobj(source, sink, length=1024 * 1024)
            extracted.append(target)
    return extracted


def extract_tar(archive: Path, destination: Path) -> list[Path]:
    extracted: list[Path] = []
    total = 0
    with tarfile.open(archive, mode="r:*") as tf:
        members = tf.getmembers()
        for index, member in enumerate(members, 1):
            path = safe_member_path(member.name)
            target = destination.joinpath(*path.parts)
            if member.issym() or member.islnk() or member.isdev():
                raise DiscoveryProofsError(f"link/device not allowed in source archive: {member.name}")
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            if not member.isfile():
                continue
            total += member.size
            ensure_limits(index, total)
            source = tf.extractfile(member)
            if source is None:
                raise DiscoveryProofsError(f"cannot read archive member: {member.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            with source, target.open("wb") as sink:
                shutil.copyfileobj(source, sink, length=1024 * 1024)
            extracted.append(target)
    return extracted


def looks_like_tex(data: bytes) -> bool:
    sample = data[:65536].decode("utf-8", errors="ignore")
    return any(token in sample for token in ("\\documentclass", "\\begin{document}", "\\def", "\\section"))


def extract_archive(archive: Path, destination: Path) -> tuple[str, list[Path]]:
    destination.mkdir(parents=True, exist_ok=True)
    if zipfile.is_zipfile(archive):
        return "zip", extract_zip(archive, destination)
    try:
        if tarfile.is_tarfile(archive):
            return "tar", extract_tar(archive, destination)
    except tarfile.TarError:
        pass
    raw = archive.read_bytes()
    if raw.startswith(b"\x1f\x8b"):
        try:
            decompressed = gzip.decompress(raw)
        except OSError as exc:
            raise DiscoveryProofsError(f"invalid gzip source: {exc}") from exc
        if len(decompressed) > MAX_EXTRACTED:
            raise DiscoveryProofsError("gzip source exceeds extracted-size limit")
        nested = destination.parent / "_decompressed"
        nested.write_bytes(decompressed)
        try:
            if tarfile.is_tarfile(nested):
                return "gzip-tar", extract_tar(nested, destination)
        finally:
            if nested.exists():
                nested.unlink()
        name = "main.tex" if looks_like_tex(decompressed) else "source.dat"
        target = destination / name
        target.write_bytes(decompressed)
        return "gzip-single", [target]
    name = "main.tex" if looks_like_tex(raw) else "source.dat"
    target = destination / name
    shutil.copy2(archive, target)
    return "plain", [target]


def normalize_zip(source_dir: Path, destination: Path) -> None:
    files = sorted(path for path in source_dir.rglob("*") if path.is_file())
    if not files:
        raise DiscoveryProofsError("arXiv source archive extracted no regular files")
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            relative = path.relative_to(source_dir).as_posix()
            info = zipfile.ZipInfo(relative)
            info.date_time = (1980, 1, 1, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zf.writestr(info, path.read_bytes())


def download(url: str, destination: Path) -> dict[str, str | int | None]:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "discovery-proofs/1.0 (mathematical literature source archival)",
            "Accept": "application/octet-stream, application/x-eprint, application/gzip, application/x-tar, */*",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response, destination.open("wb") as handle:
            total = 0
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > MAX_DOWNLOAD:
                    raise DiscoveryProofsError("arXiv source download exceeds size limit")
                handle.write(chunk)
            return {
                "final_url": response.geturl(),
                "content_type": response.headers.get_content_type(),
                "content_length": total,
                "etag": response.headers.get("ETag"),
                "last_modified": response.headers.get("Last-Modified"),
            }
    except urllib.error.URLError as exc:
        raise DiscoveryProofsError(f"arXiv source download failed: {exc}") from exc


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem-dir", type=Path, required=True)
    parser.add_argument("--id", required=True, dest="arxiv_id")
    parser.add_argument("--source-file", type=Path, help="ingest an already downloaded arXiv source archive")
    parser.add_argument("--title", default="")
    parser.add_argument("--used-for", action="append", default=[])
    parser.add_argument("--agent", default="root")
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        problem_dir = args.problem_dir.resolve()
        load_problem_state(problem_dir)
        arxiv_id = canonicalize_arxiv_id(args.arxiv_id)
        safe_id = arxiv_id.replace("/", "_")
        record_dir = problem_dir / "literature" / "arxiv" / safe_id
        manifest_path = problem_dir / "literature" / "arxiv" / "manifest.json"
        manifest = read_json(manifest_path, expected_type=dict)
        existing = next((r for r in manifest.get("records", []) if r.get("arxiv_id") == arxiv_id), None)
        if existing and not args.force:
            source_zip = problem_dir / existing["normalized_source_zip"]
            if source_zip.is_file() and sha256_file(source_zip) == existing.get("normalized_source_sha256"):
                print(json.dumps(existing, indent=2))
                return 0
            raise DiscoveryProofsError("manifest record exists but archive is missing or changed; use --force to reacquire")

        with tempfile.TemporaryDirectory(prefix="dp-arxiv-") as temp_name:
            temp = Path(temp_name)
            raw_path = temp / "source-download"
            if args.source_file:
                source = args.source_file.resolve()
                if not source.is_file():
                    raise DiscoveryProofsError(f"source file does not exist: {source}")
                if source.stat().st_size > MAX_DOWNLOAD:
                    raise DiscoveryProofsError("source file exceeds size limit")
                shutil.copy2(source, raw_path)
                transport = {
                    "final_url": None,
                    "content_type": None,
                    "content_length": source.stat().st_size,
                    "etag": None,
                    "last_modified": None,
                    "ingested_from": str(source),
                }
                acquisition = "local-ingest"
            else:
                quoted = urllib.parse.quote(arxiv_id, safe="/")
                url = f"https://export.arxiv.org/e-print/{quoted}"
                transport = download(url, raw_path)
                acquisition = "arxiv-e-print"

            src_dir_temp = temp / "src"
            archive_type, extracted = extract_archive(raw_path, src_dir_temp)
            normalized_temp = temp / "source.zip"
            normalize_zip(src_dir_temp, normalized_temp)

            if record_dir.exists():
                shutil.rmtree(record_dir)
            (record_dir / "src").parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(src_dir_temp, record_dir / "src")
            shutil.copy2(normalized_temp, record_dir / "source.zip")
            shutil.copy2(raw_path, record_dir / "original-download")

        tex_files = sorted(
            relative_posix(path, problem_dir)
            for path in (record_dir / "src").rglob("*.tex")
            if path.is_file()
        )
        other_source_files = sorted(
            relative_posix(path, problem_dir)
            for path in (record_dir / "src").rglob("*")
            if path.is_file() and path.suffix.lower() in {".sty", ".cls", ".bib", ".bbl"}
        )
        record = {
            "arxiv_id": arxiv_id,
            "title": args.title,
            "acquisition": acquisition,
            "source_url": f"https://export.arxiv.org/e-print/{arxiv_id}",
            "archive_type": archive_type,
            "record_dir": relative_posix(record_dir, problem_dir),
            "normalized_source_zip": relative_posix(record_dir / "source.zip", problem_dir),
            "normalized_source_sha256": sha256_file(record_dir / "source.zip"),
            "original_download": relative_posix(record_dir / "original-download", problem_dir),
            "original_download_sha256": sha256_file(record_dir / "original-download"),
            "source_directory": relative_posix(record_dir / "src", problem_dir),
            "tex_files": tex_files,
            "support_files": other_source_files,
            "file_count": sum(1 for path in (record_dir / "src").rglob("*") if path.is_file()),
            "used_for": args.used_for,
            "acquired_by": args.agent,
            "acquired_at": utc_now(),
            "transport": transport,
        }
        records = [r for r in manifest.setdefault("records", []) if r.get("arxiv_id") != arxiv_id]
        records.append(record)
        manifest["records"] = sorted(records, key=lambda item: item["arxiv_id"])
        manifest["updated_at"] = utc_now()
        write_json(manifest_path, manifest)

        with (problem_dir / "literature" / "search_log.md").open("a", encoding="utf-8") as log:
            log.write(
                f"\n## {utc_now()} — arXiv {arxiv_id}\n\n"
                f"- Agent: `{args.agent}`\n"
                f"- Acquisition: `{acquisition}`\n"
                f"- Source archive: `{record['normalized_source_zip']}`\n"
                f"- SHA-256: `{record['normalized_source_sha256']}`\n"
                f"- TeX files: {len(tex_files)}\n"
                f"- Used for: {', '.join(args.used_for) if args.used_for else 'not yet assigned'}\n"
            )
        print(json.dumps(record, indent=2, ensure_ascii=False))
        return 0
    except DiscoveryProofsError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
