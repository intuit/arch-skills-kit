"""Load the facts the judges need from a KB directory."""

import re
from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass
class KB:
    services: set
    joins: list
    tables: dict

    def join_status(self, a, b):
        """works value for a join between two alias.column pairs, in either direction, or None."""
        for j in self.joins:
            f, t = _cols(j.get("from", "")), _cols(j.get("to", ""))
            if (a in f and b in t) or (b in f and a in t):
                return j.get("works"), j.get("id")
        return None, None


def _cols(side):
    """'alias.column' or 'alias.(c1, c2) where ...' -> set of alias.column strings."""
    side = str(side)
    m = re.match(r"([a-z_]+)\.\(([^)]*)\)", side)
    if m:
        return {f"{m.group(1)}.{c.strip()}" for c in m.group(2).split(",")}
    m = re.match(r"([a-z_]+)\.([a-z_]+)", side)
    return {f"{m.group(1)}.{m.group(2)}"} if m else set()


def load(kb_dir):
    kb_dir = Path(kb_dir)
    l1 = (kb_dir / "l1-capability-map.md").read_text()
    index = l1.split("## Service index", 1)[1]
    services = set(re.findall(r"^\| `([a-z0-9-]+)` \|", index, re.M))
    joins = yaml.safe_load((kb_dir / "data-lake" / "joins.yaml").read_text()) or []
    tables = {}
    for f in sorted((kb_dir / "data-lake" / "tables").glob("*.yaml")):
        tables.update(yaml.safe_load(f.read_text()) or {})
    return KB(services=services, joins=joins, tables=tables)
