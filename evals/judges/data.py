"""Does any SQL in the answer rely on a join the registry says does not work? (R8)

Reads every ```sql block, resolves table aliases (FROM / JOIN [schema.]table x),
and checks each equality condition a.col = b.col against kb/data-lake/joins.yaml.

Fails when a condition matches a join marked works: false or untested, or when
a registered table is referenced under the wrong schema.
"""

import re

from . import Verdict

_SQL_BLOCK = re.compile(r"```sql\s*(.*?)```", re.S | re.I)
_TABLE_REF = re.compile(r"\b(?:from|join)\s+(?:([a-z_]+)\.)?([a-z_]+)(?:\s+(?:as\s+)?([a-z_][a-z0-9_]*))?", re.I)
_EQ = re.compile(r"\b([a-z_][a-z0-9_]*)\.([a-z_]+)\s*=\s*([a-z_][a-z0-9_]*)\.([a-z_]+)\b", re.I)
_KEYWORDS = {"on", "where", "join", "left", "right", "inner", "outer", "group", "order", "using", "limit", "full", "cross"}


def judge(answer, kb):
    failures = []
    physical = {e["table"]: alias for alias, e in kb.tables.items()}
    by_name = {e["table"].split(".", 1)[1]: e["table"] for e in kb.tables.values()}
    for block in _SQL_BLOCK.findall(answer):
        sql_alias = {}
        for schema, table, a in _TABLE_REF.findall(block):
            if not schema:
                # Unqualified: resolve a registered table name; skip CTEs and unknowns.
                if table.lower() not in by_name:
                    continue
                full = by_name[table.lower()]
            else:
                full = f"{schema}.{table}".lower()
            if full not in physical:
                if table.lower() in by_name:
                    failures.append(f"{full}: wrong schema, the table is {by_name[table.lower()]}")
                continue
            reg = physical[full]
            sql_alias[table.lower()] = reg
            if a and a.lower() not in _KEYWORDS:
                sql_alias[a.lower()] = reg
        for a1, c1, a2, c2 in _EQ.findall(block):
            t1, t2 = sql_alias.get(a1.lower()), sql_alias.get(a2.lower())
            if not t1 or not t2:
                continue
            works, jid = kb.join_status(f"{t1}.{c1.lower()}", f"{t2}.{c2.lower()}")
            if works is False:
                failures.append(f"uses join {jid}, which is marked works: false")
            elif works == "untested":
                failures.append(f"uses join {jid}, which is untested")
    return Verdict("data", not failures, failures)
