#!/usr/bin/env python3
"""Shared helpers for the domain-general autoresearch loop scripts.

The scripts intentionally use only the Python standard library. They are meant to be
safe to run inside arbitrary research repositories before project-specific tools exist.
"""
from __future__ import annotations

import csv
import datetime as _dt
import hashlib
import html
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple

SCHEMA_VERSION = "autoresearch-loop-v1"

REQUIRED_RECORD_FILES = [
    "ACTIVE_CONTRACT.yaml",
    "INDEX.md",
    "FRONTIER.md",
    "TODO.md",
    "TODO_COMPLETED.md",
    "RESOURCE_LEDGER.md",
    "DATA_LEDGER.md",
    "RESULTS_LEDGER.md",
]

REQUIRED_LOOP_FILES = [
    "manifest.json",
    "goal_contract_snapshot.yaml",
    "loop.md",
    "metrics.json",
    "evidence_ledger.csv",
    "reference_log.md",
    "resource_log.md",
    "decision_log.md",
    "reviewer_log.md",
    "verification.md",
    "compute_profile.json",
]

REQUIRED_LOOP_DIRS = [
    "main",
    "agents",
    "research",
    "literature",
    "latex",
    "scripts",
    "data_refs",
    "results_snapshots",
    "figures",
    "logs",
    "checks",
    "artifacts",
    "branches",
]

EVIDENCE_HEADER = [
    "loop",
    "claim_id",
    "claim",
    "evidence_type",
    "source",
    "command_or_method",
    "result",
    "directness",
    "status",
    "supersedes",
    "notes",
]

GITIGNORE_MARKER_START = "# >>> autoresearch-loop generated ignores >>>"
GITIGNORE_MARKER_END = "# <<< autoresearch-loop generated ignores <<<"
GITIGNORE_SNIPPET = f"""{GITIGNORE_MARKER_START}
# Keep huge or mutable research assets out of git. Track manifests, ledgers, hashes, and small snapshots instead.
data/raw/
data/downloads/
data/cache/
data/external/
results/runs/
results/cache/
results/tmp/
*.ckpt
*.pt
*.pth
*.onnx
*.h5
*.hdf5
*.parquet
*.feather
*.npy
*.npz
*.zarr/
*.tfrecord
*.bag
*.mcap
*.sqlite
*.db
*.bin
*.dat
*.zip
*.tar
*.tar.gz
*.7z
!data/README.md
!data/manifests/
!data/manifests/**
!results/README.md
!results/index.json
!results/current/
!results/current/**
!traces/**
{GITIGNORE_MARKER_END}
"""


def utc_now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def write_text(path: Path, text: str, overwrite: bool = False) -> None:
    if path.exists() and not overwrite:
        return
    ensure_dir(path.parent)
    path.write_text(text, encoding="utf-8")


def append_text(path: Path, text: str) -> None:
    ensure_dir(path.parent)
    with path.open("a", encoding="utf-8") as f:
        f.write(text)


def read_json(path: Path, default: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if not path.exists():
        return {} if default is None else dict(default)
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: Dict[str, Any]) -> None:
    ensure_dir(path.parent)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256_text(text: str) -> str:
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def slugify(text: str, max_len: int = 38) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    if not text:
        text = "loop"
    return (text[:max_len].strip("_") or "loop")


def yaml_quote(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{text}"'


def write_simple_yaml(path: Path, data: Dict[str, Any]) -> None:
    lines: List[str] = []
    for key, value in data.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            if value:
                for item in value:
                    lines.append(f"  - {yaml_quote(item)}")
            else:
                lines.append("  []")
        elif isinstance(value, dict):
            lines.append(f"{key}:")
            if value:
                for k2, v2 in value.items():
                    lines.append(f"  {k2}: {yaml_quote(v2)}")
            else:
                lines.append("  {}")
        else:
            lines.append(f"{key}: {yaml_quote(value)}")
    write_text(path, "\n".join(lines) + "\n", overwrite=True)


def git_root(path: Path) -> Optional[Path]:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=str(path), text=True, capture_output=True, check=True,
        )
        return Path(out.stdout.strip()).resolve()
    except Exception:
        return None


def git_state(path: Path) -> Dict[str, Any]:
    root = git_root(path)
    if root is None:
        return {"available": False, "root": None, "commit": None, "dirty": None, "status": "git unavailable"}
    commit: Optional[str]
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(root), text=True, capture_output=True, check=True).stdout.strip()
    except Exception:
        commit = None
    try:
        status = subprocess.run(["git", "status", "--porcelain"], cwd=str(root), text=True, capture_output=True, check=True).stdout
    except Exception as exc:
        status = f"status failed: {exc}"
    return {"available": True, "root": str(root), "commit": commit, "dirty": bool(status.strip()), "status": status}


def git_commit(path: Path, message: str, paths: Iterable[Path]) -> Tuple[bool, str]:
    root = git_root(path)
    if root is None:
        return False, "git unavailable"
    rels: List[str] = []
    for p in paths:
        try:
            rels.append(str(Path(p).resolve().relative_to(root)))
        except Exception:
            rels.append(str(p))
    try:
        subprocess.run(["git", "add", "--", *rels], cwd=str(root), text=True, capture_output=True, check=True)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=str(root), text=True, capture_output=True, check=True).stdout
        if not status.strip():
            return False, "nothing to commit"
        out = subprocess.run(["git", "commit", "-m", message], cwd=str(root), text=True, capture_output=True, check=True)
        return True, out.stdout + out.stderr
    except subprocess.CalledProcessError as exc:
        return False, (exc.stdout or "") + (exc.stderr or "")


def append_gitignore(root: Path) -> None:
    path = root / ".gitignore"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if GITIGNORE_MARKER_START in text:
        return
    if text and not text.endswith("\n"):
        text += "\n"
    write_text(path, text + "\n" + GITIGNORE_SNIPPET, overwrite=True)


def next_loop_number(root: Path) -> int:
    traces = root / "traces"
    nums: List[int] = []
    if traces.exists():
        for p in traces.iterdir():
            if p.is_dir():
                m = re.match(r"loop_(\d{4})_", p.name)
                if m:
                    nums.append(int(m.group(1)))
    return max(nums, default=-1) + 1


def latest_loop_dir(root: Path) -> Path:
    traces = root / "traces"
    loops = sorted([p for p in traces.glob("loop_[0-9][0-9][0-9][0-9]_*") if p.is_dir()])
    if not loops:
        raise SystemExit("No loop folders found. Run init_autoresearch_goal.py first.")
    return loops[-1]


def find_loop_dir(root: Path, loop: str) -> Path:
    traces = root / "traces"
    if loop == "latest":
        return latest_loop_dir(root)
    if loop.isdigit():
        prefix = f"loop_{int(loop):04d}_"
        matches = [p for p in traces.iterdir() if p.is_dir() and p.name.startswith(prefix)] if traces.exists() else []
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise SystemExit(f"Ambiguous loop number {loop}: {[str(m) for m in matches]}")
    p = Path(loop)
    if p.exists():
        return p.resolve()
    p = traces / loop
    if p.exists():
        return p.resolve()
    raise SystemExit(f"Loop not found: {loop}")


def active_contract_text(root: Path) -> str:
    path = root / "records" / "ACTIVE_CONTRACT.yaml"
    if path.exists():
        return path.read_text(encoding="utf-8")
    return "goal: null\nstatus: provisional\n"


def write_evidence_header(path: Path) -> None:
    if path.exists():
        return
    ensure_dir(path.parent)
    with path.open("w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(EVIDENCE_HEADER)


def append_index_md(root: Path, loop_dir: Path, title: str, status: str) -> None:
    records = root / "records"
    ensure_dir(records)
    path = records / "INDEX.md"
    if not path.exists():
        path.write_text("# Autoresearch Index\n\n| Loop | Title | Status | Path | Updated UTC |\n|---|---|---|---|---|\n", encoding="utf-8")
    rel = relative_to_root(root, loop_dir)
    append_text(path, f"| {loop_dir.name} | {title} | {status} | `{rel}` | {utc_now()} |\n")


def relative_to_root(root: Path, path: Path) -> str:
    try:
        return str(Path(path).resolve().relative_to(root.resolve()))
    except Exception:
        return str(path)


def _package_version(name: str) -> Optional[str]:
    try:
        from importlib import metadata
        return metadata.version(name)
    except Exception:
        return None


def _torch_cuda_probe(timeout_s: int = 6) -> Optional[Dict[str, Any]]:
    code = (
        "import json, torch; "
        "print(json.dumps({'version': torch.__version__, "
        "'cuda_available': bool(torch.cuda.is_available()), "
        "'cuda_device_count': int(torch.cuda.device_count()), "
        "'devices': [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())] if torch.cuda.is_available() else []}))"
    )
    try:
        out = subprocess.run([sys.executable, "-c", code], text=True, capture_output=True, check=True, timeout=timeout_s)
        return json.loads(out.stdout)
    except Exception:
        version = _package_version("torch")
        return {"version": version, "cuda_available": None, "cuda_device_count": None, "probe": "timed_out_or_unavailable"} if version else None


def default_compute_profile(root: Path) -> Dict[str, Any]:
    profile: Dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "created_at_utc": utc_now(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "memory_bytes": None,
        "gpu": [],
        "gpu_available": False,
        "torch": None,
        "jax": {"version": _package_version("jax")},
        "tensorflow": {"version": _package_version("tensorflow")},
        "recommendation": "Use CPU for small text, bookkeeping, and I/O-bound work. Prefer GPU for neural training, large simulations, dense linear algebra, and other accelerator-friendly workloads when available.",
    }
    try:
        pages = os.sysconf("SC_PHYS_PAGES")
        page_size = os.sysconf("SC_PAGE_SIZE")
        profile["memory_bytes"] = int(pages * page_size)
    except Exception:
        pass
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"],
            text=True, capture_output=True, check=True, timeout=5,
        ).stdout.strip()
        for line in out.splitlines():
            parts = [pp.strip() for pp in line.split(",")]
            profile["gpu"].append({"name": parts[0] if parts else line, "memory_total": parts[1] if len(parts) > 1 else None, "driver_version": parts[2] if len(parts) > 2 else None, "source": "nvidia-smi"})
        profile["gpu_available"] = bool(profile["gpu"])
    except Exception:
        pass
    torch_probe = _torch_cuda_probe()
    if torch_probe:
        profile["torch"] = torch_probe
        if torch_probe.get("cuda_available"):
            profile["gpu_available"] = True
            if not profile["gpu"]:
                for name in torch_probe.get("devices", []):
                    profile["gpu"].append({"name": name, "source": "torch"})
    return profile


def metrics_template(run_scale: str, full_run_required: bool) -> Dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "run_scale": run_scale,
        "full_run_required": full_run_required,
        "direct_metrics": [],
        "guardrail_metrics": [],
        "data_inputs": [],
        "result_outputs": [],
        "snapshot_outputs": [],
        "notes": "Fill metrics before accepting a substantive loop. Smoke runs are plumbing evidence, not final proof unless explicitly allowed by the goal contract.",
    }


def loop_template(manifest: Dict[str, Any]) -> str:
    n = manifest.get("loop_number", "NNNN")
    title = manifest.get("title", "Untitled loop")
    return f"""# Loop {n} - {title}

## Goal condition targeted

{manifest.get('target_condition', 'TBD')}

## Hypothesis

{manifest.get('hypothesis', 'TBD')}

## Planned full-run gate

- Run scale: {manifest.get('run_scale', 'pending')}
- Full run required: {manifest.get('full_run_required', True)}

## Resource resolution

- Data/API/paper/tool blockers: pending.
- Fallback route: pending.

## Research

- Pending.

## Implementation or action

- Pending.

## Data and main results references

- Root data lives under `data/` and should be referenced here by manifest/hash, not copied into this loop folder.
- Root goal results live under `results/`; only small significant snapshots should be copied into this trace.

## Artifacts and commands

- Pending.

## Metrics

- See `metrics.json`.

## Verification

- See `verification.md`.

## Critic and reviewer findings

- See `reviewer_log.md`.

## Result

- Pending.

## Verdict

Pending.

## Next action

- Pending.
"""


def reference_template(manifest: Dict[str, Any]) -> str:
    return f"""# Reference Log

Loop: {manifest.get('loop_number', 'NNNN')}

## Sources inspected

- Pending.

## Search details when literature is used

- Database or source:
- Query string:
- Date searched UTC:
- Records found:
- Records screened:
- Records included:
- Exclusion rule:
- Unresolved sources:

## Findings

- Pending.

Accepted loops require sources, repo paths, artifacts, commands, datasets, protocols, instrument records, or an explicit reason why references were not relevant.
"""


def resource_template(manifest: Dict[str, Any]) -> str:
    return f"""# Resource Log

Loop: {manifest.get('loop_number', 'NNNN')}

## Blocker resolution

Use this when data, papers, APIs, instruments, compute, credentials, or algorithms are missing.

| Need | Status | Attempted route | Open-source/local fallback | Evidence | Decision |
|---|---|---|---|---|---|
| Pending | pending | TBD | TBD | TBD | TBD |

## Dataset handling

- Do not invent or synthesize data unless the goal contract explicitly allows it.
- Search for real datasets or authoritative source data when data are required.
- Store large data under root `data/`; record manifests and hashes here.
"""


def decision_template(manifest: Dict[str, Any]) -> str:
    return f"""# Decision Log

Loop: {manifest.get('loop_number', 'NNNN')}

| Decision | Status | Evidence | Supersedes | Notes |
|---|---|---|---|---|
| Pending | pending | TBD | | |
"""


def reviewer_template(manifest: Dict[str, Any]) -> str:
    required = manifest.get("subagents_required", [])
    required_text = "\n".join("- " + str(r) for r in required) if required else "- Reference explorer and critic reviewer for substantive accepted loops."
    return f"""# Reviewer Log

Loop: {manifest.get('loop_number', 'NNNN')}

## Required or recommended roles

{required_text}

## Reviews

| Role | Target | Evidence inspected | Findings | Status |
|---|---|---|---|---|
| Pending | TBD | TBD | TBD | pending |

`PASS` only counts when the reviewer tried to find blockers against the contract and current artifacts.
"""


def verification_template(manifest: Dict[str, Any]) -> str:
    return f"""# Verification

Loop: {manifest.get('loop_number', 'NNNN')}

## Full-run gate

- Full run required: {manifest.get('full_run_required', True)}
- Run scale: {manifest.get('run_scale', 'pending')}

## Commands or method

```bash
# pending
```

## Inputs

- Pending.

## Outputs

- Pending.

## Result

Status: pending

## Reproducibility

- Environment: see `compute_profile.json` and command logs.
- Data manifests: pending.
- Main results references: pending.
- Trace snapshots: pending.
"""


def architecture_template() -> str:
    return """flowchart TD
  A[Intake / contract] --> B[Initialize records]
  B --> C[Loop trace folder]
  C --> D[Research and resource resolution]
  D --> E[Hypothesis]
  E --> F[Implement / run]
  F --> G[Verify full-run gate]
  G --> H[Critique / review]
  H --> I{Verdict}
  I -->|accept| J[Commit and update main results]
  I -->|reject/continue/blocked| K[Commit trace and branch queue]
  J --> L[Next loop or final proof]
  K --> L
"""


def create_loop_scaffold(loop_dir: Path, description: str, manifest: Dict[str, Any], contract_text: str) -> None:
    ensure_dir(loop_dir)
    desc_slug = slugify(description, max_len=47)
    desc_name = "_" + desc_slug
    if len(desc_name) > 50:
        desc_name = desc_name[:50]
    manifest["description_file"] = desc_name
    write_text(loop_dir / desc_name, description.strip() + "\n", overwrite=True)
    for d in REQUIRED_LOOP_DIRS:
        ensure_dir(loop_dir / d)
    write_json(loop_dir / "manifest.json", manifest)
    write_text(loop_dir / "goal_contract_snapshot.yaml", contract_text, overwrite=True)
    write_text(loop_dir / "loop.md", loop_template(manifest), overwrite=False)
    write_json(loop_dir / "metrics.json", metrics_template(str(manifest.get("run_scale", "pending")), bool(manifest.get("full_run_required", True))))
    write_evidence_header(loop_dir / "evidence_ledger.csv")
    write_text(loop_dir / "reference_log.md", reference_template(manifest), overwrite=False)
    write_text(loop_dir / "resource_log.md", resource_template(manifest), overwrite=False)
    write_text(loop_dir / "decision_log.md", decision_template(manifest), overwrite=False)
    write_text(loop_dir / "reviewer_log.md", reviewer_template(manifest), overwrite=False)
    write_text(loop_dir / "verification.md", verification_template(manifest), overwrite=False)
    write_json(loop_dir / "compute_profile.json", default_compute_profile(loop_dir))
    write_text(loop_dir / "figures" / "loop_architecture.mmd", architecture_template(), overwrite=False)


def ensure_root_scaffold(root: Path, write_gitignore: bool = True) -> None:
    for d in ["records", "traces", "data", "data/manifests", "results", "results/current", "resources"]:
        ensure_dir(root / d)
    write_text(root / "data" / "README.md", "# Data\n\nStore real datasets, downloads, source-data manifests, and checksums here. Do not copy large datasets into loop traces.\n", overwrite=False)
    write_text(root / "results" / "README.md", "# Results\n\nStore main goal-level outputs here. Loop traces may reference these and keep only small snapshots.\n", overwrite=False)
    write_json(root / "results" / "index.json", {"schema_version": SCHEMA_VERSION, "updated_at_utc": utc_now(), "results": []}) if not (root / "results" / "index.json").exists() else None
    records = root / "records"
    write_text(records / "INDEX.md", "# Autoresearch Index\n\n| Loop | Title | Status | Path | Updated UTC |\n|---|---|---|---|---|\n", overwrite=False)
    write_text(records / "FRONTIER.md", "# Frontier\n\nNo accepted loop yet.\n", overwrite=False)
    write_text(records / "TODO.md", "# Active TODO\n\n", overwrite=False)
    write_text(records / "TODO_COMPLETED.md", "# Completed TODO\n\n", overwrite=False)
    write_text(records / "RESOURCE_LEDGER.md", "# Resource Ledger\n\n| Loop | Need | Status | Resolution | Evidence |\n|---|---|---|---|---|\n", overwrite=False)
    write_text(records / "DATA_LEDGER.md", "# Data Ledger\n\n| Dataset | Status | Location | Hash/Version | License | Notes |\n|---|---|---|---|---|---|\n", overwrite=False)
    write_text(records / "RESULTS_LEDGER.md", "# Results Ledger\n\n| Result | Loop | Location | Hash | Status | Notes |\n|---|---|---|---|---|---|\n", overwrite=False)
    if write_gitignore:
        append_gitignore(root)


def collect_artifact_hashes(loop_dir: Path, max_size_bytes: int = 100 * 1024 * 1024) -> Dict[str, str]:
    hashes: Dict[str, str] = {}
    include_dirs = ["main", "agents", "research", "literature", "latex", "scripts", "data_refs", "results_snapshots", "figures", "logs", "checks", "artifacts", "branches"]
    for d in include_dirs:
        base = loop_dir / d
        if not base.exists():
            continue
        for p in base.rglob("*"):
            if p.is_file() and p.stat().st_size <= max_size_bytes:
                hashes[str(p.relative_to(loop_dir))] = sha256_file(p)
    return hashes


def evidence_rows(path: Path) -> List[Dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def has_supported_evidence(path: Path) -> bool:
    rows = evidence_rows(path)
    return any((r.get("status") or "").lower() in {"supported", "superseded", "pass", "accepted"} and (r.get("source") or r.get("command_or_method")) for r in rows)


def has_reviewer_pass(path: Path) -> bool:
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        low = line.lower()
        if "pass" in low and "pending" not in low and "tbd" not in low and "does not count" not in low:
            return True
    return False


def metric_pass_count(metrics: Dict[str, Any]) -> int:
    count = 0
    for group in ["direct_metrics", "guardrail_metrics", "metrics", "guardrails"]:
        items = metrics.get(group, [])
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and item.get("passed") is True:
                    count += 1
    return count


def html_escape(x: Any) -> str:
    return html.escape("" if x is None else str(x), quote=True)


def loop_sort_key(path: Path) -> int:
    m = re.search(r"loop_(\d{4})_", path.name)
    return int(m.group(1)) if m else -1


def scan_loops(root: Path) -> List[Dict[str, Any]]:
    loops: List[Dict[str, Any]] = []
    traces = root / "traces"
    if not traces.exists():
        return loops
    for loop_dir in sorted([p for p in traces.iterdir() if p.is_dir() and p.name.startswith("loop_")], key=loop_sort_key):
        manifest = read_json(loop_dir / "manifest.json", {})
        metrics = read_json(loop_dir / "metrics.json", {})
        manifest["_path"] = relative_to_root(root, loop_dir)
        manifest["_metrics"] = metrics
        loops.append(manifest)
    return loops


def update_html_index(root: Path) -> Path:
    records = root / "records"
    ensure_dir(records)
    loops = scan_loops(root)
    rows = []
    details = []
    for item in loops:
        loop_no = item.get("loop_number", "?")
        loop_id = f"loop-{loop_no}"
        title = item.get("title") or item.get("slug") or item.get("_path")
        status = item.get("verdict") or item.get("status") or "started"
        verification = item.get("verification_status", "pending")
        started = item.get("started_at_utc") or item.get("created_at_utc", "")
        ended = item.get("ended_at_utc") or item.get("updated_at_utc", "")
        path = item.get("_path", "")
        rows.append(f"<tr><td>{html_escape(loop_no)}</td><td><a href='#{loop_id}'>{html_escape(title)}</a></td><td>{html_escape(status)}</td><td>{html_escape(verification)}</td><td>{html_escape(started)}</td><td>{html_escape(ended)}</td><td><code>{html_escape(path)}</code></td></tr>")
        m = item.get("_metrics", {})
        metric_lines = []
        for group in ["direct_metrics", "guardrail_metrics", "metrics", "guardrails"]:
            vals = m.get(group, []) if isinstance(m, dict) else []
            if vals:
                metric_lines.append(f"<h4>{html_escape(group)}</h4><table><tr><th>Name</th><th>Observed</th><th>Target</th><th>Unit</th><th>Passed</th><th>Source</th></tr>")
                for metric in vals:
                    if isinstance(metric, dict):
                        metric_lines.append(
                            "<tr>" + "".join(
                                f"<td>{html_escape(metric.get(k, ''))}</td>" for k in ["name", "observed", "target", "unit", "passed", "data_source"]
                            ) + "</tr>"
                        )
                metric_lines.append("</table>")
        manifest_json = html_escape(json.dumps({k: v for k, v in item.items() if k != "_metrics"}, indent=2, sort_keys=True))
        metrics_json = html_escape(json.dumps(m, indent=2, sort_keys=True))
        details.append(f"""
<section class='card' id='{loop_id}'>
  <h2>Loop {html_escape(loop_no)}: {html_escape(title)}</h2>
  <p><b>Path:</b> <code>{html_escape(path)}</code></p>
  <p><b>Verdict:</b> {html_escape(status)} | <b>Verification:</b> {html_escape(verification)} | <b>Run scale:</b> {html_escape(item.get('run_scale', ''))}</p>
  <p><b>Started:</b> {html_escape(started)} | <b>Ended/updated:</b> {html_escape(ended)}</p>
  <p><b>Target:</b> {html_escape(item.get('target_condition', ''))}</p>
  <p><b>Hypothesis:</b> {html_escape(item.get('hypothesis', ''))}</p>
  {''.join(metric_lines) if metric_lines else '<p>No metrics recorded yet.</p>'}
  <details><summary>manifest.json</summary><pre>{manifest_json}</pre></details>
  <details><summary>metrics.json</summary><pre>{metrics_json}</pre></details>
</section>""")
    html_text = f"""<!doctype html>
<html lang='en'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>Autoresearch Loop Index</title>
<style>
body {{ font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 2rem; line-height: 1.45; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ border: 1px solid #ccc; padding: 0.35rem 0.5rem; vertical-align: top; }}
th {{ background: #f4f4f4; text-align: left; }}
.card {{ border: 1px solid #bbb; border-radius: 0.5rem; padding: 1rem; margin: 1rem 0; }}
pre {{ white-space: pre-wrap; background: #f7f7f7; padding: 1rem; overflow-x: auto; }}
code {{ background: #f7f7f7; padding: 0.1rem 0.25rem; }}
</style>
</head>
<body>
<h1>Autoresearch Loop Index</h1>
<p>Generated at {html_escape(utc_now())}. This file embeds loop manifest and metric snapshots so it can be opened directly in a browser.</p>
<table>
<tr><th>Loop</th><th>Name</th><th>Verdict/status</th><th>Verification</th><th>Started</th><th>Ended/updated</th><th>Path</th></tr>
{''.join(rows) if rows else '<tr><td colspan="7">No loops found.</td></tr>'}
</table>
{''.join(details)}
</body>
</html>
"""
    path = records / "index.html"
    write_text(path, html_text, overwrite=True)
    return path
