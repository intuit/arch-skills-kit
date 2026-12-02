"""Score one answer against one benchmark case."""

from pathlib import Path

import yaml

from judges import data, grounding, rules, structure
from judges.kb import load

EVALS = Path(__file__).parent
DEFAULT_KB = EVALS.parent / "examples" / "rides" / "kb"


def load_cases(cases_dir=EVALS / "cases"):
    return [yaml.safe_load(p.read_text()) for p in sorted(Path(cases_dir).glob("*.yaml"))]


def score(case, answer, kb):
    """Run every judge that applies to the case. Returns a list of Verdicts."""
    skill = case.get("skill", "none")
    return [
        structure.judge(answer, skill),
        grounding.judge(answer, skill, kb),
        rules.judge(answer, case.get("checks")),
        data.judge(answer, kb),
    ]


def passed(verdicts):
    return all(verdicts)


def kb(path=DEFAULT_KB):
    return load(path)
