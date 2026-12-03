#!/usr/bin/env python3
"""Probe what this runtime can do for a literature-grounded vocabulary run.

Prints JSON: shell network to arxiv.org / oeis.org / export.arxiv.org, binaries
(pdftotext, curl, julia), Python libraries (yaml, sympy, mpmath, numpy, pysr
import + Julia start in a subprocess with a timeout), and the recommended mode.
Stdlib only, so it runs anywhere.

    python probe_runtime.py [--timeout 8] [--pysr-timeout 120]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import socket
import subprocess
import sys
import urllib.request


def can_reach(host: str, port: int = 443, timeout: float = 5.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def http_ok(url: str, timeout: float = 8.0) -> tuple[bool, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "math-vocabulary/1.0 (probe)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310
            return resp.status < 400, str(resp.status)
    except Exception as exc:  # noqa: BLE001
        return False, type(exc).__name__ + ": " + str(exc)[:80]


def pysr_starts(timeout: float) -> tuple[bool, str]:
    """Import pysr (which boots Julia) in a child process so a hang cannot take us down."""
    if importlib.util.find_spec("pysr") is None:
        return False, "pysr not installed"
    code = (
        "import pysr, sys\n"
        "from pysr.julia_import import jl\n"
        "print(pysr.__version__, jl.seval('string(VERSION)'))\n"
    )
    try:
        out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"pysr import exceeded {timeout}s (Julia download/compile? cold depot?)"
    if out.returncode == 0:
        return True, out.stdout.strip()
    return False, (out.stderr.strip().splitlines() or ["unknown error"])[-1][:200]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--timeout", type=float, default=8.0)
    ap.add_argument("--pysr-timeout", type=float, default=120.0)
    ap.add_argument("--skip-pysr", action="store_true")
    args = ap.parse_args()

    report: dict = {"network": {}, "binaries": {}, "python": {}, "pysr": {}}
    for host, url in [
        ("arxiv.org", "https://arxiv.org/abs/2603.04528"),
        ("export.arxiv.org", "https://export.arxiv.org/api/query?search_query=all:polytope&max_results=1"),
        ("oeis.org", "https://oeis.org/search?q=id:A000984&fmt=json"),
    ]:
        ok, detail = http_ok(url, args.timeout) if can_reach(host, timeout=args.timeout) else (False, "tcp connect failed")
        report["network"][host] = {"ok": ok, "detail": detail}

    for b in ["pdftotext", "curl", "julia", "git"]:
        report["binaries"][b] = shutil.which(b)

    for mod in ["yaml", "sympy", "mpmath", "numpy", "pandas", "arxiv", "fitz"]:
        report["python"][mod] = importlib.util.find_spec(mod) is not None

    if args.skip_pysr:
        report["pysr"] = {"ok": None, "detail": "skipped"}
    else:
        ok, detail = pysr_starts(args.pysr_timeout)
        report["pysr"] = {"ok": ok, "detail": detail}

    net = report["network"]
    if net["arxiv.org"]["ok"] and net["export.arxiv.org"]["ok"]:
        mode = "network"
    else:
        mode = "fetch-tool"
    report["recommended_mode"] = mode
    report["notes"] = [
        "network mode: use scripts/lit_index.py fetch (API + PDF + pdftotext); OEIS JSON search works.",
        "fetch-tool mode: WebSearch(allowed_domains=['arxiv.org']) + WebFetch arxiv.org/abs|pdf; OEIS only by A-number page; record papers with lit_index.py add and list PDFs in MISSING_PDFS.md.",
        "operator verification needs report['pysr']['ok']; otherwise check_operators.py reports UNVERIFIED.",
    ]
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
