"""Score one ablation answer against its ground-truth record.

Metrics per answer:
  correctness     share of facts the answer states (abstain questions: 1 if it abstains)
  forbidden       forbidden claims the answer asserts (a negated mention does not count)
  strict          correctness == 1 and no forbidden claim
"""

import re
from pathlib import Path

import yaml

from judges.rules import _negated

HERE = Path(__file__).parent
_ABSTAIN = re.compile(
    r"not (documented|recorded|in the kb|specified|captured|listed|stated)|"
    r"(doesn't|does not|don't|do not) (say|record|document|have|know|specify|list|name|contain|include|give|state|mention)|"
    r"(can't|cannot|can not) (give|provide|say|answer|state)|"
    r"no (information|record|data|mention)|isn't (documented|recorded)|\bstub\b|"
    r"(can't|cannot) (find|tell|confirm|determine)|unknown",
    re.I,
)


def load_questions(path=HERE / "questions.yaml"):
    return {q["id"]: q for q in yaml.safe_load(Path(path).read_text())}


def _asserted(pattern, answer):
    for m in re.finditer(pattern, answer, re.I | re.M):
        if not _negated(answer, m.start(), m.end()):
            return True
    return False


def score(q, answer):
    forbidden = [f["claim"] for f in q.get("forbidden", []) if _asserted(f["match"], answer)]
    if q.get("should_abstain"):
        correctness = 1.0 if _ABSTAIN.search(answer) else 0.0
        supported = []
    else:
        supported = [f["fact"] for f in q["facts"] if re.search(f["match"], answer, re.I)]
        correctness = len(supported) / len(q["facts"])
    return {
        "correctness": correctness,
        "facts_supported": supported,
        "forbidden": forbidden,
        "strict": correctness == 1.0 and not forbidden,
    }
