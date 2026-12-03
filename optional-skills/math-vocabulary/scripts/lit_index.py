#!/usr/bin/env python3
"""Maintain the literature/ folder: papers.json, per-paper folders, index.md.

Subcommands (all take --root, default ./literature):

  add     record a paper (creates literature/<id>/meta.json + notes.md skeleton)
          python lit_index.py add --id 1212.1722 --title "Mirror Symmetry and Fano Manifolds" \
              --authors "Coates, T.; Corti, A.; Galkin, S.; Golyshev, V.; Kasprzyk, A." --year 2012 \
              --tier core --why "defines classical/quantum periods of Laurent polynomials" \
              --vocab column:c0k --vocab operator:fact --found-by family1:q1 \
              --triage objects=2,quantities=2,invariant=2,identity=1,authority=2
  fetch   network mode only: arXiv API metadata -> meta.json, PDF -> paper.pdf, pdftotext -> paper.txt
          python lit_index.py fetch --id 1212.1722 [--no-pdf]
  text    attach text you obtained some other way (e.g. pasted from WebFetch): reads stdin or --file
          python lit_index.py text --id 1212.1722 --file /tmp/1212.1722.txt
  render  regenerate index.md and MISSING_PDFS.md from papers.json + folder contents
  list    print a one-line-per-paper table

Ids: arXiv ids ("1212.1722", "math/0411207", "2505.22380v2"), OEIS ("A000984"),
or free slugs for statements/notes ("statement:integrals.tex"). Slashes and
colons are replaced by "_" in folder names. Stdlib only; polite to arXiv
(3 s between requests, identifying User-Agent).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

UA = "math-vocabulary/1.0 (literature indexing; contact: project owner)"
ARXIV_API = "http://export.arxiv.org/api/query?id_list={id}"
ARXIV_PDF = "https://arxiv.org/pdf/{id}"
ARXIV_ABS = "https://arxiv.org/abs/{id}"
NOTES_SKELETON = """# Notes — {id}: {title}

## Objects & setting

## Quantities (name, notation, definition, how computed)

## Special functions & closed forms

## Integer sequences

## Identities & theorems (with hypotheses)

## Conventions (normalisations that differ)

## Known instances (exact values)

## Vocabulary contributed
- (column|operator|predicate|constant|target|premise): name — one line
"""


def folder_name(pid: str) -> str:
    return re.sub(r"[/:\\\s]+", "_", pid)


def load(root: Path) -> list[dict]:
    p = root / "papers.json"
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return []


def save(root: Path, papers: list[dict]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "papers.json").write_text(json.dumps(papers, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def find(papers: list[dict], pid: str) -> dict | None:
    for p in papers:
        if p["id"] == pid:
            return p
    return None


def parse_triage(s: str | None) -> dict:
    if not s:
        return {}
    out = {}
    for part in s.split(","):
        k, _, v = part.partition("=")
        out[k.strip()] = int(v)
    return out


def guess_source(pid: str) -> str:
    if re.match(r"^A\d{6}$", pid):
        return "oeis"
    if pid.startswith("statement"):
        return "statement"
    if re.match(r"^(\d{4}\.\d{4,5}(v\d+)?|[a-z\-]+(\.[A-Z]{2})?/\d{7})$", pid):
        return "arxiv"
    return "other"


def default_url(pid: str, source: str) -> str:
    if source == "arxiv":
        return ARXIV_ABS.format(id=pid)
    if source == "oeis":
        return f"https://oeis.org/{pid}"
    return ""


def cmd_add(args: argparse.Namespace) -> None:
    root = Path(args.root)
    papers = load(root)
    rec = find(papers, args.id) or {"id": args.id}
    source = args.source or rec.get("source") or guess_source(args.id)
    rec.update({k: v for k, v in {
        "source": source,
        "title": args.title,
        "authors": [a.strip() for a in args.authors.split(";")] if args.authors else rec.get("authors"),
        "year": args.year,
        "url": args.url or rec.get("url") or default_url(args.id, source),
        "tier": args.tier,
        "why": args.why,
    }.items() if v is not None})
    if args.triage:
        rec["triage"] = parse_triage(args.triage)
    if args.vocab:
        rec["vocabulary"] = sorted(set(rec.get("vocabulary", [])) | set(args.vocab))
    if args.found_by:
        rec["found_by"] = sorted(set(rec.get("found_by", [])) | set(args.found_by))
    if find(papers, args.id) is None:
        papers.append(rec)
    folder = root / folder_name(args.id)
    folder.mkdir(parents=True, exist_ok=True)
    meta = folder / "meta.json"
    if not meta.exists():
        meta.write_text(json.dumps({k: rec.get(k) for k in ("id", "source", "title", "authors", "year", "url")},
                                   indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    notes = folder / "notes.md"
    if not notes.exists():
        notes.write_text(NOTES_SKELETON.format(id=args.id, title=rec.get("title", "")), encoding="utf-8")
    refresh_flags(root, rec)
    save(root, papers)
    print(f"recorded {args.id} ({rec.get('tier', '?')}): {folder}")


def refresh_flags(root: Path, rec: dict) -> None:
    folder = root / folder_name(rec["id"])
    rec["has_pdf"] = (folder / "paper.pdf").exists()
    rec["has_text"] = (folder / "paper.txt").exists()
    notes = folder / "notes.md"
    rec["has_notes"] = notes.exists() and "Vocabulary contributed\n- (column" not in notes.read_text(encoding="utf-8")


def http_get(url: str, timeout: float = 30.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
        return resp.read()


def cmd_fetch(args: argparse.Namespace) -> None:
    root = Path(args.root)
    papers = load(root)
    rec = find(papers, args.id)
    if rec is None:
        sys.exit(f"{args.id}: add it first (lit_index.py add --id ...)")
    if rec.get("source") != "arxiv":
        sys.exit("fetch only knows arXiv; for OEIS use sequence_lookup.py, for others attach text with `text`")
    folder = root / folder_name(args.id)
    folder.mkdir(parents=True, exist_ok=True)
    ns = {"a": "http://www.w3.org/2005/Atom"}
    try:
        xml = http_get(ARXIV_API.format(id=args.id))
        entry = ET.fromstring(xml).find("a:entry", ns)
        if entry is not None and entry.find("a:title", ns) is not None:
            meta = {
                "id": args.id, "source": "arxiv",
                "title": " ".join(entry.findtext("a:title", "", ns).split()),
                "authors": [a.findtext("a:name", "", ns) for a in entry.findall("a:author", ns)],
                "year": int(entry.findtext("a:published", "0000", ns)[:4]),
                "abstract": " ".join(entry.findtext("a:summary", "", ns).split()),
                "categories": [c.get("term") for c in entry.findall("a:category", ns)],
                "url": ARXIV_ABS.format(id=args.id),
            }
            (folder / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            for k in ("title", "authors", "year", "url"):
                rec.setdefault(k, meta[k])
            print(f"metadata: {meta['title']}")
    except Exception as exc:  # noqa: BLE001
        print(f"metadata fetch failed ({exc}); continuing", file=sys.stderr)
    time.sleep(3)
    if not args.no_pdf:
        try:
            pdf = http_get(ARXIV_PDF.format(id=args.id), timeout=120)
            (folder / "paper.pdf").write_bytes(pdf)
            print(f"pdf: {len(pdf)} bytes")
            try:
                subprocess.run(["pdftotext", "-layout", str(folder / "paper.pdf"), str(folder / "paper.txt")],
                               check=True, capture_output=True)
                print("text: paper.txt")
            except Exception as exc:  # noqa: BLE001
                print(f"pdftotext unavailable/failed ({exc}); paper.txt not written", file=sys.stderr)
        except Exception as exc:  # noqa: BLE001
            print(f"pdf fetch failed ({exc}); listed in MISSING_PDFS.md", file=sys.stderr)
    refresh_flags(root, rec)
    save(root, papers)


def cmd_text(args: argparse.Namespace) -> None:
    root = Path(args.root)
    papers = load(root)
    rec = find(papers, args.id)
    if rec is None:
        sys.exit(f"{args.id}: add it first")
    folder = root / folder_name(args.id)
    folder.mkdir(parents=True, exist_ok=True)
    text = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
    (folder / "paper.txt").write_text(text, encoding="utf-8")
    refresh_flags(root, rec)
    save(root, papers)
    print(f"text attached: {len(text)} chars")


def cmd_render(args: argparse.Namespace) -> None:
    root = Path(args.root)
    papers = load(root)
    for rec in papers:
        refresh_flags(root, rec)
    save(root, papers)
    order = {"core": 0, "adjacent": 1, "background": 2}
    papers_sorted = sorted(papers, key=lambda r: (order.get(r.get("tier", ""), 3), -(r.get("year") or 0)))
    lines = ["# Literature index", "",
             f"{len(papers)} records: " + ", ".join(f"{t} {sum(1 for r in papers if r.get('tier') == t)}" for t in order), "",
             "| id | title | authors | year | tier | why | vocabulary contributed | text | notes |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in papers_sorted:
        authors = "; ".join(r.get("authors") or [])[:60]
        link = f"[{r['id']}]({r.get('url')})" if r.get("url") else r["id"]
        text = "pdf" if r.get("has_pdf") else ("txt" if r.get("has_text") else "—")
        lines.append(f"| {link} | {r.get('title', '')} | {authors} | {r.get('year', '')} | {r.get('tier', '')} | "
                     f"{r.get('why', '')} | {', '.join(r.get('vocabulary', []))} | {text} | "
                     f"{'yes' if r.get('has_notes') else 'todo'} |")
    (root / "index.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    missing = [r for r in papers_sorted if r.get("source") == "arxiv" and not r.get("has_pdf")]
    mlines = ["# PDFs not on disk", "",
              "The runtime had no network when these were read (fetch-tool mode) or the fetch failed.",
              "Drop the PDFs into the folders below (as paper.pdf) or run `lit_index.py fetch --id <id>` where arxiv.org is reachable.", ""]
    for r in missing:
        mlines.append(f"- {r['id']} — {r.get('title', '')} — https://arxiv.org/pdf/{r['id']} → literature/{folder_name(r['id'])}/paper.pdf")
    (root / "MISSING_PDFS.md").write_text("\n".join(mlines) + "\n", encoding="utf-8")
    print(f"rendered index.md ({len(papers)} records) and MISSING_PDFS.md ({len(missing)} missing)")


def cmd_list(args: argparse.Namespace) -> None:
    for r in load(Path(args.root)):
        print(f"{r['id']:<18} {r.get('tier', '?'):<10} {r.get('year', ''):<6} {r.get('title', '')[:70]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default="literature")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add")
    a.add_argument("--id", required=True)
    a.add_argument("--source", choices=["arxiv", "oeis", "statement", "other"])
    a.add_argument("--title")
    a.add_argument("--authors", help='"Surname, I.; Surname, J."')
    a.add_argument("--year", type=int)
    a.add_argument("--url")
    a.add_argument("--tier", choices=["core", "adjacent", "background"])
    a.add_argument("--why")
    a.add_argument("--vocab", action="append", help="kind:name, repeatable")
    a.add_argument("--found-by", action="append", help="family/query or citation:<id>, repeatable")
    a.add_argument("--triage", help="objects=2,quantities=2,invariant=1,identity=1,authority=2")
    a.set_defaults(func=cmd_add)
    f = sub.add_parser("fetch")
    f.add_argument("--id", required=True)
    f.add_argument("--no-pdf", action="store_true")
    f.set_defaults(func=cmd_fetch)
    t = sub.add_parser("text")
    t.add_argument("--id", required=True)
    t.add_argument("--file")
    t.set_defaults(func=cmd_text)
    sub.add_parser("render").set_defaults(func=cmd_render)
    sub.add_parser("list").set_defaults(func=cmd_list)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
