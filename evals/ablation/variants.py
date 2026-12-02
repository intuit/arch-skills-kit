"""Build the KB variants for the ablation study.

Each variant is a self-contained directory (CLAUDE.md, a copy of core/, and a
transformed kb/) written OUTSIDE the kit, so a run cannot read the original KB
by walking up the tree.

  full                   the KB as it is
  no_labels              CURRENT / DIRECTIONAL / GAP markers removed; the words around them kept
  no_dep_graph           dependency-graph.yaml removed (L2 dependency tables kept)
  no_negative_knowledge  recorded failures removed: joins marked false/untested,
                         join caveats, key traps and column notes, unreliable columns,
                         L2 "Gotchas" and boundary "Common mistakes" sections.
                         Positive facts (e.g. "online_periods is keyed by driver_num")
                         stay, so a careful reader can still derive the right route

  python -m ablation.variants [--out DIR]
"""

import argparse
import re
import shutil
import tempfile
from pathlib import Path

import yaml

KIT = Path(__file__).resolve().parents[2]
SOURCE = KIT / "examples" / "rides"
DEFAULT_OUT = Path(tempfile.gettempdir()) / "arch-skills-kit-ablation"
VARIANTS = ["full", "no_labels", "no_dep_graph", "no_negative_knowledge"]

CLAUDE_MD = """# Rides Marketplace — architecture agent

`kb/` is the architecture knowledge base for the Rides Marketplace, a ride-hailing platform. Answer as its architecture agent, as if the platform is running in production. Answer only from `kb/`.

@core/persona.md
@core/rules.md
@core/conventions.md
"""

_LABEL = re.compile(r"\*\*(CURRENT|DIRECTIONAL|GAP)\*\*\s*—\s*")
_LABEL_HEADING = re.compile(r"\s*_\((Current|Directional|Gap)\)_", re.I)


def strip_labels(kb):
    for md in kb.rglob("*.md"):
        text = _LABEL.sub("", md.read_text())
        md.write_text(_LABEL_HEADING.sub("", text))


def strip_negative_knowledge(kb):
    joins = kb / "data-lake" / "joins.yaml"
    kept = [j for j in yaml.safe_load(joins.read_text()) if j.get("works") in (True, "partial")]
    for j in kept:
        j.pop("caveat", None)
    joins.write_text(yaml.safe_dump(kept, sort_keys=False))
    keys = kb / "data-lake" / "keys.yaml"
    data = yaml.safe_load(keys.read_text())
    for entry in data.values():
        entry["traps"] = []
        for col in entry.get("columns", []):
            col.pop("note", None)
    keys.write_text(yaml.safe_dump(data, sort_keys=False))
    for f in (kb / "data-lake" / "tables").glob("*.yaml"):
        tables = yaml.safe_load(f.read_text())
        for t in tables.values():
            t["unreliable"] = []
        f.write_text(yaml.safe_dump(tables, sort_keys=False))
    for md in list((kb / "l2").glob("*.md")) + list((kb / "boundaries").glob("*.md")):
        md.write_text(re.sub(r"\n## (Gotchas|Common mistakes)\n.*?(?=\n## |\Z)", "\n", md.read_text(), flags=re.S))


def check_isolation(root, name):
    """Fail loudly if a variant still contains what it is supposed to remove."""
    kb = root / "kb"
    # Knowledge files only: the data-lake README describes the registry format generically.
    files = [p for p in kb.rglob("*") if p.is_file() and p.name != "README.md"]
    text = "\n".join(p.read_text() for p in files)
    problems = []
    if "examples/rides" in (root / "CLAUDE.md").read_text():
        problems.append("CLAUDE.md points at the original KB")
    if name == "no_labels" and re.search(r"\*\*(CURRENT|DIRECTIONAL|GAP)\*\*", text):
        problems.append("labels remain")
    if name == "no_dep_graph" and (kb / "dependency-graph.yaml").exists():
        problems.append("dependency graph remains")
    if name == "no_negative_knowledge" and re.search(r"works: (false|untested)|## Gotchas|## Common mistakes|caveat:|traps:\s*\n\s*-|note:", text):
        problems.append("negative knowledge remains")
    if problems:
        raise SystemExit(f"isolation check failed for {name}: {problems}")


def build(out=DEFAULT_OUT):
    out = Path(out)
    for name in VARIANTS:
        root = out / name
        if root.exists():
            shutil.rmtree(root)
        shutil.copytree(SOURCE / "kb", root / "kb")
        shutil.copytree(KIT / "core", root / "core")
        (root / "CLAUDE.md").write_text(CLAUDE_MD)
        if name == "no_labels":
            strip_labels(root / "kb")
        elif name == "no_dep_graph":
            (root / "kb" / "dependency-graph.yaml").unlink()
        elif name == "no_negative_knowledge":
            strip_negative_knowledge(root / "kb")
        check_isolation(root, name)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    print(f"variants written to {build(ap.parse_args().out)}")
