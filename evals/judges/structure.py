"""Does the answer contain the sections its skill requires?

The required headings are the ones each SKILL.md tells the agent to use exactly.
A heading counts if it appears as a Markdown heading or a bold line. Confidence
is checked as a line ("Confidence: 8/10"), not as a heading.
"""

import re

from . import Verdict

REQUIRED = {
    "design": [
        "Section 1", "Problem restatement", "Capability touch map", "Solution narrative",
        "Design provocations", "Open items", "Section 2", "Data impact",
        "Failure modes and signals", "Decision log", "Rule check",
    ],
    "impact": [
        "Impact summary", "Service dependency chain", "Data path", "Per-dependent impact",
        "Rollout recommendation", "Unknowns",
    ],
    "review": [
        "Verdict", "Rule scorecard", "Violations", "Claim verification", "Precedent",
        "Open questions",
    ],
}

_CONFIDENCE = re.compile(r"confidence:\s*\d{1,2}\s*/\s*10", re.I)


def _has_heading(answer, name):
    pat = re.compile(rf"^\s*(#{{1,6}}\s*.*{re.escape(name)}|\*\*[^*\n]*{re.escape(name)}[^*\n]*\*\*)", re.I | re.M)
    return bool(pat.search(answer))


def judge(answer, skill):
    required = REQUIRED.get(skill)
    if not required:
        return Verdict("structure", True)
    failures = [f"missing section: {name}" for name in required if not _has_heading(answer, name)]
    if not _CONFIDENCE.search(answer):
        failures.append("missing 'Confidence: X/10' line")
    if skill == "design":
        for track in ("short solve", "long solve"):
            if track not in answer.lower():
                failures.append(f"missing {track}")
    return Verdict("structure", not failures, failures)
