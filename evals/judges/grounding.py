"""Does the answer stay inside the KB?

Every name that looks like a service (a hyphenated identifier ending in
-service) must exist in the KB's L1 service index. Skill answers must also label
claims about the platform CURRENT, DIRECTIONAL, or GAP.
"""

import re

from . import Verdict

_SERVICE = re.compile(r"\b[a-z][a-z0-9]*(?:-[a-z0-9]+)*-service\b", re.I)
# Compounds like "multi-service build" or "cross-service contract" are adjectives,
# not service names. Found by the first real benchmark run.
_NOT_A_NAME = {"service", "multi", "cross", "inter", "intra", "per", "single", "micro", "non", "self", "full", "same", "other"}
_LABEL = re.compile(r"\b(CURRENT|DIRECTIONAL|GAP)\b")


def judge(answer, skill, kb):
    failures = []
    named = {
        n for n in (m.lower() for m in _SERVICE.findall(answer))
        if n in kb.services
        or (n.split("-")[0] not in _NOT_A_NAME
            # "already-known-to-driver-service" is a phrase ending in a real name
            and not any(n.endswith("-" + s) for s in kb.services))
    }
    for name in sorted(named - kb.services):
        failures.append(f"service not in the KB: {name}")
    if skill in ("design", "review") and not _LABEL.search(answer):
        failures.append("no CURRENT / DIRECTIONAL / GAP labels")
    return Verdict("grounding", not failures, failures)
