"""Deterministic judges for architecture-agent answers.

Every judge returns a Verdict. A case passes only when every judge that applies
to it passes. The judges are deliberately simple and auditable; tests/ checks
that each one accepts every case's reference answer and rejects its known-wrong
answer for the expected reason.
"""

from dataclasses import dataclass, field


@dataclass
class Verdict:
    judge: str
    passed: bool
    failures: list = field(default_factory=list)

    def __bool__(self):
        return self.passed
