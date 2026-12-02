"""Check that an architecture KB is consistent with itself.

Usage: python tools/lint_kb.py <path to kb/>

Checks:
  - every markdown file has frontmatter with a valid content_type
  - every L2 has owner, domain, a valid confidence, and a state_as_of date
  - every service in the L1 service index has an L2, and every L2 is in the index
  - dependency-graph writes match data-lake produced_by, in both directions
  - every join references known table aliases and has a valid works value
  - every key column references a known table alias
  - relative references to boundaries/ and decisions/ files resolve

Exits non-zero if any check fails. Needs PyYAML.
"""

import re
import sys
from pathlib import Path

import yaml

CONTENT_TYPES = {"current-state", "arch-direction", "mixed", "proposal"}
CONFIDENCE = {"code-read", "declared", "derived", "stub"}
WORKS = {True, False, "partial", "untested"}


def frontmatter(path):
    text = path.read_text()
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    return yaml.safe_load(text[4:end]) or {}


def lint(kb):
    errors = []

    def err(msg):
        errors.append(msg)

    for md in sorted(kb.rglob("*.md")):
        fm = frontmatter(md)
        rel = md.relative_to(kb)
        if fm is None:
            err(f"{rel}: missing frontmatter")
            continue
        if fm.get("content_type") not in CONTENT_TYPES:
            err(f"{rel}: content_type must be one of {sorted(CONTENT_TYPES)}")

    l2_dir = kb / "l2"
    l2_names = {p.stem for p in l2_dir.glob("*.md")} if l2_dir.exists() else set()
    for name in sorted(l2_names):
        fm = frontmatter(l2_dir / f"{name}.md") or {}
        for field in ("owner", "domain", "state_as_of"):
            if not fm.get(field):
                err(f"l2/{name}.md: missing {field}")
        if fm.get("confidence") not in CONFIDENCE:
            err(f"l2/{name}.md: confidence must be one of {sorted(CONFIDENCE)}")

    l1 = kb / "l1-capability-map.md"
    if not l1.exists():
        err("l1-capability-map.md: missing")
    else:
        index = l1.read_text().split("## Service index", 1)
        indexed = set(re.findall(r"^\| `([a-z0-9-]+)` \|", index[1], re.M)) if len(index) == 2 else set()
        if not indexed:
            err("l1-capability-map.md: no '## Service index' table found")
        for name in sorted(indexed - l2_names):
            err(f"l1 service index lists {name} but l2/{name}.md does not exist")
        for name in sorted(l2_names - indexed):
            err(f"l2/{name}.md exists but {name} is not in the L1 service index")

    tables = {}
    for f in sorted((kb / "data-lake" / "tables").glob("*.yaml")):
        for alias, entry in (yaml.safe_load(f.read_text()) or {}).items():
            tables[alias] = entry

    graph_file = kb / "dependency-graph.yaml"
    if graph_file.exists():
        services = (yaml.safe_load(graph_file.read_text()) or {}).get("services", {})
        for name in sorted(set(services) - l2_names):
            err(f"dependency-graph lists {name} but l2/{name}.md does not exist")
        writes = {(svc, t) for svc, e in services.items() for t in (e.get("writes") or [])}
        produced = {(e.get("produced_by"), alias) for alias, e in tables.items()}
        for svc, t in sorted(writes - produced):
            err(f"dependency-graph: {svc} writes {t}, but tables/ says {t} is produced_by {tables.get(t, {}).get('produced_by', 'nothing (unknown table)')}")
        for svc, t in sorted(produced - writes):
            err(f"tables/: {t} is produced_by {svc}, but dependency-graph does not list it under {svc}.writes")

    joins_file = kb / "data-lake" / "joins.yaml"
    if joins_file.exists():
        seen = set()
        for j in yaml.safe_load(joins_file.read_text()) or []:
            jid = j.get("id")
            if jid in seen:
                err(f"joins.yaml: duplicate id {jid}")
            seen.add(jid)
            if j.get("works") not in WORKS:
                err(f"joins.yaml {jid}: works must be true, false, partial, or untested")
            for side in ("from", "to"):
                alias = re.split(r"[.( ]", str(j.get(side, "")), maxsplit=1)[0]
                if alias not in tables:
                    err(f"joins.yaml {jid}: {side} references unknown table alias '{alias}'")

    keys_file = kb / "data-lake" / "keys.yaml"
    if keys_file.exists():
        for key, entry in (yaml.safe_load(keys_file.read_text()) or {}).items():
            for col in entry.get("columns") or []:
                if col.get("table") not in tables:
                    err(f"keys.yaml {key}: unknown table alias '{col.get('table')}'")

    for md in sorted(kb.rglob("*.md")):
        for ref in re.findall(r"`((?:boundaries|decisions)/[A-Za-z0-9_.-]+)`", md.read_text()):
            target = kb / ref
            if not target.exists() and not list(kb.glob(ref + "*")):
                err(f"{md.relative_to(kb)}: reference to {ref} does not resolve")

    return errors


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    kb = Path(sys.argv[1])
    errors = lint(kb)
    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(errors)} error(s) in {kb}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
