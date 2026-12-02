"""A fake `claude` CLI, so the runner tests never start the real one."""

import json
import subprocess

import pytest


class FakeClaude:
    """Stands in for subprocess.run and records every command it is given."""

    def __init__(self):
        self.calls = []
        self.reply("ok", result={})

    def reply(self, *texts, result=None, returncode=0, stderr=""):
        """Set the next output: one assistant event per text, then a result event if given."""
        events = [{"type": "assistant", "message": {"content": [{"type": "text", "text": t}]}} for t in texts]
        if result is not None:
            events.append({"type": "result", **result})
        self.stdout = "\n".join(json.dumps(e) for e in events)
        self.returncode, self.stderr = returncode, stderr

    def __call__(self, cmd, **kwargs):
        self.calls.append((cmd, kwargs))
        return subprocess.CompletedProcess(cmd, self.returncode, self.stdout, self.stderr)


@pytest.fixture
def fake_claude(monkeypatch):
    fake = FakeClaude()
    monkeypatch.setattr(subprocess, "run", fake)
    return fake


def table_row(report, *first_cells):
    """The cells of the first Markdown table row that starts with these cells."""
    for line in report.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[:len(first_cells)] == list(first_cells):
            return cells
    raise AssertionError(f"no table row starts with {first_cells}:\n{report}")
