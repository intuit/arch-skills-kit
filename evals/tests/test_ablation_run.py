"""Tests for the ablation runner and the variant isolation checks, with a fake `claude` CLI."""

import json
import shutil
import sys
from pathlib import Path

import pytest
import yaml

from ablation import run, scoring, variants

ANSWERS = yaml.safe_load((Path(__file__).parent / "ablation_answers.yaml").read_text())
QIDS = {q["question"]: qid for qid, q in scoring.load_questions().items()}


def test_ask_runs_claude_read_only_and_isolated(fake_claude, tmp_path):
    fake_claude.reply("dispatch-service decides.", result={"total_cost_usd": 0.01, "modelUsage": {"m": {}}})
    row = run.ask("Who decides?", tmp_path, model="haiku")

    cmd, kwargs = fake_claude.calls[0]
    assert cmd[:3] == ["claude", "-p", "Who decides?"]
    assert cmd[cmd.index("--allowedTools") + 1] == "Read,Grep,Glob"
    assert cmd[cmd.index("--setting-sources") + 1] == "project,local"
    assert "--strict-mcp-config" in cmd
    # A variant carries its own CLAUDE.md; loading the kit would leak the original KB.
    assert "--plugin-dir" not in cmd and "--add-dir" not in cmd
    assert cmd[-2:] == ["--model", "haiku"]
    assert kwargs["cwd"] == tmp_path
    assert (row["answer"], row["cost_usd"], row["model"]) == ("dispatch-service decides.", 0.01, "m")


def test_ask_reports_output_with_no_result_event(fake_claude, tmp_path):
    fake_claude.reply(returncode=1, stderr="not signed in")
    assert run.ask("q", tmp_path)["error"] == "not signed in"


def test_ask_reports_a_failed_or_errored_result(fake_claude, tmp_path):
    fake_claude.reply(result={"result": "overloaded"}, returncode=1)
    assert run.ask("q", tmp_path)["error"] == "overloaded"
    fake_claude.reply(result={"is_error": True, "result": "rate limited"})
    assert run.ask("q", tmp_path)["error"] == "rate limited"


def test_a_run_interleaves_variants_and_scores_each_answer(tmp_path, monkeypatch):
    root = tmp_path / "variants"
    calls = []

    def fake_ask(question, cwd, model=None):
        calls.append((question, cwd, model))
        if len(calls) == 8:
            return {"seconds": 1.0, "error": "timeout"}
        qid = QIDS[question]
        return {"seconds": 1.0, "answer": ANSWERS[qid]["right" if cwd.name == "full" else "wrong"]}

    monkeypatch.setattr(variants, "build", lambda: root)
    monkeypatch.setattr(run, "ask", fake_ask)
    monkeypatch.setattr(run, "HERE", tmp_path)
    monkeypatch.setattr(sys, "argv", ["run", "--variants", "full,no_labels",
                                      "--question", "F-02", "--question", "F-03", "--reps", "2"])
    run.main()

    (run_dir,) = (tmp_path / "runs").iterdir()
    manifest = json.loads((run_dir / "manifest.json").read_text())
    assert manifest == {"variants": ["full", "no_labels"], "questions": ["F-02", "F-03"], "reps": 2,
                        "model": "CLI default"}
    rows = [json.loads(line) for line in (run_dir / "raw.jsonl").read_text().splitlines()]
    # Variants alternate inside each question and rep, so drift does not line up with one variant.
    assert [(r["rep"], r["question"], r["variant"]) for r in rows] == [
        (rep, q, v) for rep in (1, 2) for q in ("F-02", "F-03") for v in ("full", "no_labels")]
    assert [c[1] for c in calls] == [root / r["variant"] for r in rows]
    assert all(r["score"]["strict"] for r in rows if r["variant"] == "full")
    assert not any(r["score"]["strict"] for r in rows[:-1] if r["variant"] == "no_labels")
    assert rows[-1]["error"] == "timeout" and "score" not in rows[-1]


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    return variants.build(tmp_path_factory.mktemp("variants"))


def test_build_writes_every_variant_outside_the_kit(built):
    for name in variants.VARIANTS:
        assert (built / name / "CLAUDE.md").read_text() == variants.CLAUDE_MD
        assert (built / name / "core").is_dir() and (built / name / "kb").is_dir()
        assert variants.KIT not in (built / name).resolve().parents
    assert (built / "full" / "kb" / "dependency-graph.yaml").exists()
    assert not (built / "no_dep_graph" / "kb" / "dependency-graph.yaml").exists()


def test_rebuilding_replaces_a_stale_variant(tmp_path):
    variants.build(tmp_path)
    stale = tmp_path / "full" / "kb" / "stale.md"
    stale.write_text("left over from an earlier build")
    variants.build(tmp_path)
    assert not stale.exists()


def _first_md(kb, sub=""):
    return next(p for p in sorted((kb / sub).rglob("*.md")) if p.name != "README.md")


def _point_at_original(kb):
    (kb.parent / "CLAUDE.md").write_text("Read examples/rides/kb first.")


def _add_label(kb):
    md = _first_md(kb)
    md.write_text(md.read_text() + "\n**CURRENT** — still here\n")


def _restore_graph(kb):
    (kb / "dependency-graph.yaml").write_text("edges: []\n")


def _add_gotchas(kb):
    md = _first_md(kb, "l2")
    md.write_text(md.read_text() + "\n## Gotchas\n- still here\n")


@pytest.mark.parametrize("name, tamper, problem", [
    ("full", _point_at_original, "CLAUDE.md points at the original KB"),
    ("no_labels", _add_label, "labels remain"),
    ("no_dep_graph", _restore_graph, "dependency graph remains"),
    ("no_negative_knowledge", _add_gotchas, "negative knowledge remains"),
])
def test_isolation_check_catches_a_leaky_variant(built, tmp_path, name, tamper, problem):
    root = tmp_path / name
    shutil.copytree(built / name, root)
    variants.check_isolation(root, name)
    tamper(root / "kb")
    with pytest.raises(SystemExit, match=problem):
        variants.check_isolation(root, name)
