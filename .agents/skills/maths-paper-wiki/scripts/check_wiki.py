#!/usr/bin/env python3
"""Check wiki structure and local references, never mathematical validity (Python 3.9+)."""

import argparse
from collections import Counter
from graphlib import CycleError, TopologicalSorter
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


PAGES = "index notation assumptions reading-map proof-map sources questions review".split()
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\Z")
REVIEW = {"unreviewed", "source-checked", "argument-reviewed", "needs-attention"}
KINDS = set("definition assumption construction lemma proposition theorem corollary claim example counterexample remark conjecture external".split())
SCHEMAS = {
    "sources": dict(id="id", label="text", version="text", location="text", access={"read", "partial", "unavailable"}),
    "entries": dict(id="id", kind=KINDS, title="text", page="text", origin={"paper", "background", "assistant", "alternative"}, sources=list, assumptions=list, review=REVIEW),
    "proof_steps": dict(id="id", target="id", route="text", page="text", requires=list, assumptions=list, conclusion="text", reason="text", basis={"explicit", "reconstructed", "external", "proposed"}, sources=list, review=REVIEW),
    "reading_links": {"from": "id", "to": "id", "relation": {"explains", "motivates", "example-of", "needed-to-state"}, "reason": "text"},
    "coverage": dict(source="id", locator="text", status={"read", "partial", "unread"}, notes=str),
    "questions": dict(id="id", page="text", affects=list, status={"open", "resolved"}, description="text"),
}
NOTICE = "Structural checks only: mathematical correctness, source fidelity and completeness are not verified."


def blank(text):
    return re.sub(r"[^\n]", " ", text)


def without_code_blocks(text):
    """Handle common code/list layouts; this is not a full CommonMark parser."""
    text = re.sub(r"<!--[\s\S]*?-->", lambda m: blank(m[0]), text)
    output, fence, list_indents = [], None, []
    previous_blank, indented_code = True, False
    for line in text.splitlines(keepends=True):
        mark = re.match(r"\s*(?:>\s*)*(`{3,}|~{3,})(.*)$", line)
        if fence:
            output.append(blank(line))
            if mark and mark[1][0] == fence[0] and len(mark[1]) >= fence[1] and not mark[2].strip():
                fence = None
        elif mark:
            fence = (mark[1][0], len(mark[1]))
            output.append(blank(line))
        else:
            plain = re.sub(r"^(?: {0,3}> ?)+", "", line.expandtabs(4))
            if not plain.strip():
                output.append(line)
                previous_blank = True
                continue
            indent = len(plain) - len(plain.lstrip())
            while list_indents and indent < list_indents[-1]:
                list_indents.pop()
            floor = list_indents[-1] if list_indents else 0
            indented_code = indent >= floor + 4 and (previous_blank or indented_code)
            marker = re.match(r" *(?:[-+*]|\d+[.)]) +", plain)
            if marker and not indented_code:
                list_indents.append(marker.end())
            output.append(blank(line) if indented_code else line)
            previous_blank = False
    return "".join(output)


class HTMLAnchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.names = set()

    def handle_starttag(self, tag, attrs):
        self.names.update(value for key, value in attrs if value and (key == "id" or (tag == "a" and key == "name")))


def anchors(text):
    """Common GitHub-style headings, including duplicate suffixes, plus HTML anchors."""
    text = without_code_blocks(text)
    parser = HTMLAnchors()
    # Code spans and escaped '<' are rendered literally, not as HTML elements.
    html_text = re.sub(r"(?<!`)(`+)(?!`)(.*?)(?<!`)\1(?!`)", lambda m: blank(m[0]), text, flags=re.S)
    html_text = re.sub(r"(\\+)<", lambda m: m[1] + ("&lt;" if len(m[1]) % 2 else "<"), html_text)
    parser.feed(html_text)
    result, used = parser.names, set()
    lines = text.splitlines()
    for number, line in enumerate(lines):
        match = re.match(r"^ {0,3}#{1,6}(?:\s+|$)(.*)", line)
        heading = re.sub(r"\s+#+\s*$", "", match[1]) if match else None
        if heading is None and number and re.fullmatch(r" {0,3}(?:=+|-+)\s*", line):
            previous = lines[number - 1]
            # A setext underline must follow paragraph text, not an ATX heading,
            # list item, block quote, or another underline/thematic break.
            block_start = r"^ {0,3}(?:#{1,6}(?:\s|$)|>|[-+*]\s|\d+[.)]\s|(?:=+|-+|\*+|_+)\s*$)"
            if previous.strip() and not re.match(block_start, previous):
                heading = previous.strip()
        if heading is not None:
            heading = re.sub(r"!?\[([^]]*)\]\([^)]*\)", r"\1", heading)
            heading = unescape(re.sub(r"<[^>]*>", "", heading)).lower()
            base = re.sub(r"\s", "-", re.sub(r"[^\w\s-]", "", heading))
            slug, suffix = base, 0
            while slug in used:
                suffix += 1
                slug = f"{base}-{suffix}"
            used.add(slug)
            result.add(slug)
    return result


def link_text(text):
    text = without_code_blocks(text)
    text = re.sub(r"(?<!`)(`+)(?!`)(.*?)(?<!`)\1(?!`)", lambda m: blank(m[0]), text, flags=re.S)
    # A maths wiki can contain bracket expressions that resemble Markdown links.
    text = re.sub(r"(?<!\\)\$\$[\s\S]*?(?<!\\)\$\$|(?<!\\)\$(?!\$)[^\n]*?(?<!\\)\$|\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]", lambda m: blank(m[0]), text)
    return text


def destination(text, start):
    """Read a Markdown destination, preserving balanced parentheses and escapes."""
    start += len(text[start:]) - len(text[start:].lstrip())
    if text[start:start + 1] == "<":
        end = text.find(">", start + 1)
        return text[start + 1:end] if end >= 0 else None
    end, depth = start, 0
    while end < len(text):
        char = text[end]
        if char == "\\" and end + 1 < len(text):
            end += 2
            continue
        if (char == ")" and depth == 0) or char.isspace():
            break
        depth += (char == "(") - (char == ")")
        end += 1
    return text[start:end]


class Checker:
    def __init__(self, root):
        self.root = root.resolve()
        self.errors, self.warnings, self.pages, self.data = [], [], {}, {}
        self.counts = {}

    def shape(self, value, schema, where):
        before = len(self.errors)
        if not isinstance(value, dict):
            self.errors.append(f"{where}: expected an object")
            return False
        for key, expected in schema.items():
            item = value.get(key)
            if isinstance(expected, set):
                valid = isinstance(item, str) and item in expected
            elif expected in ("id", "text"):
                valid = isinstance(item, str) and bool(item.strip()) and (expected != "id" or bool(SLUG.fullmatch(item)))
            else:
                valid = type(item) is expected
            if not valid:
                self.errors.append(f"{where}.{key}: missing or invalid value (expected {sorted(expected) if isinstance(expected, set) else getattr(expected, '__name__', expected)})")
        for key in value.keys() - schema.keys():
            self.warnings.append(f"{where}: supplementary field {key!r} is ignored")
        return len(self.errors) == before

    def rows(self, name):
        rows = self.data.get(name, [])
        if not isinstance(rows, list):
            return []
        return [row for i, row in enumerate(rows) if self.shape(row, SCHEMAS[name], f"{name}[{i}]")]

    def unique(self, rows, keys, where):
        seen = set()
        for row in rows:
            key = tuple(row[field] for field in keys)
            if key in seen:
                self.errors.append(f"{where}: duplicate record for {', '.join(map(str, key))}")
            seen.add(key)

    def refs(self, refs, available, where, kind=None):
        seen = set()
        for ref in refs:
            if not isinstance(ref, str) or not SLUG.fullmatch(ref):
                self.errors.append(f"{where}: invalid ID {ref!r}")
                continue
            if ref in seen:
                self.errors.append(f"{where}: duplicate reference {ref}")
            seen.add(ref)
            if ref not in available:
                self.errors.append(f"{where}: unknown ID {ref}")
            elif kind and available[ref].get("kind") != kind:
                self.errors.append(f"{where}: {ref} must have kind {kind}")

    def citations(self, row, sources, required):
        where, citations = row["id"] + ".sources", row["sources"]
        if required and not citations:
            self.errors.append(f"{where}: at least one source citation is required")
        valid = [citation for i, citation in enumerate(citations) if self.shape(citation, dict(id="id", locator="text"), f"{where}[{i}]")]
        self.unique(valid, ("id", "locator"), where)
        for citation in valid:
            if citation["id"] not in sources:
                self.errors.append(f"{where}: unknown source {citation['id']}")

    def local(self, value, base, where, page=False):
        value = unescape(re.sub(r"\\([!\"#$%&'()*+,\-./:;<=>?@\[\]^_`{|}~])", r"\1", value))
        if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", value) or value.startswith("//"):
            if page:
                self.errors.append(f"{where}: page must be a relative local Markdown path")
            return
        try:
            parsed = urlsplit(value)
            path = unquote(parsed.path)
            if path.startswith("/") or "\\" in path or (page and (not path or parsed.query)):
                raise ValueError("use a relative path with forward slashes")
            target = (base.parent / path).resolve() if path else base.resolve()
            target.relative_to(self.root)
            if not target.exists():
                raise ValueError("target does not exist")
            if page and (not target.is_file() or target.suffix.lower() not in {".md", ".markdown"}):
                raise ValueError("page must be a Markdown file")
            if parsed.fragment:
                fragment = unquote(parsed.fragment)
                if target.suffix.lower() in {".md", ".markdown", ".html", ".htm"}:
                    content = self.pages.get(target)
                    if content is None:
                        content = target.read_text(encoding="utf-8")
                    if target.suffix.lower() in {".html", ".htm"}:
                        parser = HTMLAnchors()
                        parser.feed(content)
                        target_anchors = parser.names
                    else:
                        target_anchors = anchors(content)
                    if fragment not in target_anchors:
                        raise ValueError(f"anchor #{fragment} does not exist")
                else:
                    self.warnings.append(f"{where}: fragment in non-Markdown/HTML target not checked: {value}")
        except (ValueError, OSError, RuntimeError) as exc:
            self.errors.append(f"{where}: invalid local link {value!r}: {exc}")

    def markdown(self, path, content):
        text = link_text(content)
        relative = path.relative_to(self.root)
        where = lambda position: f"{relative}:{text.count(chr(10), 0, position) + 1}"
        definitions = {}
        normal = lambda label: " ".join(label.split()).casefold()
        for match in re.finditer(r"(?m)^ {0,3}\[([^]\n]+)\]:[ \t]*", text):
            label, dest = normal(match[1]), destination(text, match.end())
            if label in definitions:
                self.errors.append(f"{where(match.start())}: duplicate link definition {label!r}")
            definitions[label] = dest
            if dest is not None:
                self.local(dest, path, where(match.start()))
        for match in re.finditer(r"(?<!\\)\[(?:\\.|[^]\\\n]|\[[^]\n]*\])*\]\(", text):
            dest = destination(text, match.end())
            if dest is not None:
                self.local(dest, path, where(match.start()))
        for match in re.finditer(r"(?<!\\)\[([^]\n]+)\][ \t]*\[([^]\n]*)\]", text):
            label = normal(match[2] or match[1])
            if label not in definitions:
                self.errors.append(f"{where(match.start())}: undefined reference link {label!r}")

    def run(self):
        if not self.root.is_dir():
            self.errors.append(f"Wiki directory does not exist: {self.root}")
            return
        for name in PAGES:
            self.local(f"{name}.md", self.root / "wiki.json", "mandatory page", page=True)
        for path in sorted(self.root.rglob("*")):
            if path.is_file() and path.suffix.lower() in {".md", ".markdown"}:
                try:
                    resolved = path.resolve()
                    resolved.relative_to(self.root)
                    self.pages[resolved] = path.read_text(encoding="utf-8")
                except (ValueError, OSError, RuntimeError) as exc:
                    self.errors.append(f"Cannot read in-root Markdown file {path}: {exc}")
        for path, content in self.pages.items():
            self.markdown(path, content)
        self.counts["markdown_pages"] = len(self.pages)
        try:
            metadata = self.root / "wiki.json"
            metadata.resolve().relative_to(self.root)
            self.data = json.loads(metadata.read_text(encoding="utf-8"), object_pairs_hook=self.json_object)
        except (ValueError, OSError, RuntimeError) as exc:
            self.errors.append(f"Cannot read wiki.json: {exc}")
            return
        schema = dict(schema_version=int, title="text", scope=dict, **{key: list for key in SCHEMAS})
        self.shape(self.data, schema, "wiki.json")
        if not isinstance(self.data, dict):
            return
        if self.data.get("schema_version") != 1:
            self.errors.append("wiki.json.schema_version: expected 1")
        self.shape(self.data.get("scope"), dict(requested="text", covered="text"), "scope")
        records = {key: self.rows(key) for key in SCHEMAS}
        self.counts.update({key: len(value) for key, value in records.items()})
        for name, keys in [("sources", ("id",)), ("entries", ("id",)), ("proof_steps", ("id",)), ("questions", ("id",)), ("reading_links", ("from", "to", "relation")), ("coverage", ("source", "locator"))]:
            self.unique(records[name], keys, name)
        sources, entries, steps = ({row["id"]: row for row in records[key]} for key in ("sources", "entries", "proof_steps"))
        for identifier in entries.keys() & steps.keys():
            self.errors.append(f"Duplicate ID across entries and proof_steps: {identifier}")
        combined = {**entries, **steps}
        for row in records["entries"] + records["proof_steps"]:
            self.local(row["page"], self.root / "wiki.json", row["id"] + ".page", page=True)
            self.refs(row["assumptions"], entries, row["id"] + ".assumptions", "assumption")
            self.citations(row, sources, row.get("origin") in {"paper", "background"} or row.get("basis") in {"explicit", "external"})
            if row["review"] in {"unreviewed", "needs-attention"}:
                self.warnings.append(f"{row['id']}: review status is {row['review']}")
        for step in steps.values():
            self.refs([step["target"]], entries, step["id"] + ".target")
            self.refs(step["requires"], combined, step["id"] + ".requires")
            for ref in step["requires"]:
                if isinstance(ref, str) and ref in steps and (steps[ref]["target"], steps[ref]["route"]) != (step["target"], step["route"]):
                    self.errors.append(f"{step['id']}.requires: step {ref} belongs to a different target or proof route")
        for row in records["reading_links"]:
            for field in ("from", "to"):
                self.refs([row[field]], entries, "reading_links." + field)
        for row in records["coverage"]:
            self.refs([row["source"]], sources, "coverage.source")
            if row["status"] != "read":
                self.warnings.append(f"Coverage {row['source']} at {row['locator']}: {row['status']}")
        for row in records["questions"]:
            self.local(row["page"], self.root / "wiki.json", row["id"] + ".page", page=True)
            self.refs(row["affects"], combined, row["id"] + ".affects")
        for source in sources.values():
            if source["access"] != "read":
                self.warnings.append(f"Source {source['id']}: access is {source['access']}")
        for key in ("entries", "sources", "coverage"):
            if not records[key]:
                self.warnings.append(f"{key}: no records; scope and completeness need human review")
        try:
            TopologicalSorter({key: [ref for ref in row["requires"] if isinstance(ref, str) and ref in steps] for key, row in steps.items()}).prepare()
        except CycleError as exc:
            self.warnings.append("Proof-step dependency cycle: " + " -> ".join(exc.args[1]) + "; inspect possible induction or coarse grouping, not a proof-invalidity verdict")

    def json_object(self, pairs):
        for key, count in Counter(key for key, _ in pairs).items():
            if count > 1:
                self.errors.append(f"wiki.json: duplicate JSON key {key!r}")
        return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wiki_dir", type=Path, metavar="WIKI_DIR")
    parser.add_argument("--json", action="store_true", help="emit a machine-readable report")
    args = parser.parse_args()
    checker = Checker(args.wiki_dir)
    checker.run()
    report = dict(ok=not checker.errors, structural_only=True, notice=NOTICE, root=str(checker.root), counts=checker.counts, errors=checker.errors, warnings=checker.warnings)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"Structural wiki check: {'FAIL' if checker.errors else 'PASS'} ({len(checker.errors)} errors, {len(checker.warnings)} warnings)")
        print(NOTICE)
        for level, messages in (("ERROR", checker.errors), ("WARNING", checker.warnings)):
            for message in messages:
                print(f"{level}: {message}")
        print("Checked: " + ", ".join(f"{value} {key}" for key, value in checker.counts.items()))
    return 1 if checker.errors else 0


if __name__ == "__main__":
    sys.exit(main())
