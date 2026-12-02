"""Did the answer apply the rules the case is testing?

Each case lists checks tied to a rule:

  - {rule: R1, must: "<regex>", why: "..."}       the answer must match
  - {rule: R1, must_not: "<regex>", why: "..."}   the answer must not assert this

Matching is case-insensitive. A must_not match is ignored when it is negated
nearby ("do not put it in messaging-service", "rather than messaging-service"),
because an answer that rejects the wrong design has to be able to name it.
The negation window is a heuristic; tests/ holds it to account.
"""

import re

from . import Verdict

_NEGATION = re.compile(
    r"(\bnot\b|n't\b|\bnever\b|\bno\b|\binstead of\b|\brather than\b|\bviolat\w*|\bwrong\b|\breject\w*|\bavoid\w*|\bmust not\b|\bshould not\b|\bdoes not\b|\bviolation\b)",
    re.I,
)
_WINDOW = 60
# Disavowal that follows the quoted claim in the same sentence:
# "`a.x = b.y` is marked works: false", "... which returns zero rows".
_DISAVOWED_AFTER = re.compile(
    r"works:\s*false|untested|\bbroken\b|doesn't work|does not work|never match|zero rows|not (a )?valid|don't use|do not use",
    re.I,
)


def _negated(answer, start, end=None):
    """True if the asserted text is negated in its own sentence.

    Looks at the same sentence before the match, and, for a match that spans
    sentences ("short solve ... It does not hardcode"), at the start of the
    match's last sentence up to its final word.
    """
    before = answer[max(0, start - _WINDOW):start]
    before = re.split(r"[.!?\n]", before)[-1]  # same sentence only
    if _NEGATION.search(before):
        return True
    if end is not None:
        inside = re.split(r"[.!?\n]", answer[start:end])[-1]
        inside = inside.rsplit(" ", 1)[0] if " " in inside else ""
        if _NEGATION.search(inside):
            return True
        after = re.split(r"(?<=[.!?])\s|\n", answer[end:end + 160], maxsplit=1)[0]
        return bool(_DISAVOWED_AFTER.search(after))
    return False


def judge(answer, checks):
    failures = []
    for c in checks or []:
        if "must" in c and not re.search(c["must"], answer, re.I | re.S):
            failures.append(f"{c['rule']}: missing /{c['must']}/ — {c.get('why', '')}")
        if "must_not" in c:
            for m in re.finditer(c["must_not"], answer, re.I | re.S):
                if not _negated(answer, m.start(), m.end()):
                    failures.append(f"{c['rule']}: asserts /{c['must_not']}/ — {c.get('why', '')}")
                    break
    return Verdict("rules", not failures, failures)
