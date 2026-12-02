"""Tests for the benchmark runner, with a fake `claude` CLI."""

import json
import sys

import run_benchmark
import score

CASES = {c["id"]: c for c in score.load_cases()}
CASE_ID = sorted(CASES)[0]
KB_DIR = score.DEFAULT_KB


def test_ask_runs_claude_isolated_with_the_kit_loaded(fake_claude):
    fake_claude.reply("Section 1", "Section 2", result={"total_cost_usd": 0.12, "modelUsage": {"m1": {}, "m2": {}}})
    row = run_benchmark.ask("review this", KB_DIR, model="opus")

    cmd, kwargs = fake_claude.calls[0]
    assert cmd[:3] == ["claude", "-p", "review this"]
    assert cmd[cmd.index("--plugin-dir") + 1] == str(run_benchmark.KIT)
    assert " ".join(run_benchmark.ISOLATION) in " ".join(cmd)
    assert cmd[-2:] == ["--model", "opus"]
    assert kwargs["cwd"] == KB_DIR.parent
    # Every text block counts, not only the last message.
    assert row["answer"] == "Section 1\n\nSection 2"
    assert (row["cost_usd"], row["model"]) == (0.12, "m1,m2")


def test_parse_stream_skips_lines_that_are_not_json():
    stdout = "\n".join([
        "warning: something the CLI printed",
        json.dumps({"type": "assistant", "message": {"content": [{"type": "text", "text": "answer"}]}}),
        json.dumps({"type": "result", "total_cost_usd": 0.0}),
    ])
    assert run_benchmark.parse_stream(stdout) == ("answer", {"type": "result", "total_cost_usd": 0.0})


def test_ask_uses_the_cli_default_model_when_none_is_given(fake_claude):
    run_benchmark.ask("review this", KB_DIR)
    assert "--model" not in fake_claude.calls[0][0]


def test_ask_reports_a_failed_cli_run(fake_claude):
    fake_claude.reply(returncode=1, stderr="not signed in")
    assert run_benchmark.ask("q", KB_DIR)["error"] == "not signed in"


def test_ask_reports_output_with_no_result_event(fake_claude):
    fake_claude.reply("half an answer")
    row = run_benchmark.ask("q", KB_DIR)
    assert row["error"] == "no result event in CLI output"
    assert "half an answer" in row["raw"]


def test_ask_reports_a_result_marked_as_an_error(fake_claude):
    fake_claude.reply(result={"is_error": True, "result": "rate limited"})
    assert run_benchmark.ask("q", KB_DIR)["error"] == "rate limited"


def test_report_counts_passes_errors_and_lists_failures(capsys):
    run_benchmark.report([
        {"case": "r1-01", "rep": 1, "answer": "a", "passed": True, "failures": []},
        {"case": "r1-01", "rep": 2, "answer": "b", "passed": False, "failures": ["rules: says X"]},
        {"case": "r2-01", "rep": 1, "error": "timeout"},
    ])
    out = capsys.readouterr().out
    assert "2 answered, 1 errors" in out
    assert "ERROR r2-01 rep 1: timeout" in out
    assert "1/2 answers passed every judge" in out
    assert "r1-01    1/2" in out
    assert "rep 2: rules: says X" in out
    assert "harness failure" not in out


def test_report_calls_an_all_error_run_a_harness_failure(capsys):
    run_benchmark.report([{"case": "r1-01", "rep": 1, "error": "timeout"}])
    assert "Every run errored. Treat this as a harness failure, not a score." in capsys.readouterr().out


def test_score_only_rescores_saved_answers_without_calling_claude(tmp_path, monkeypatch, fake_claude):
    case = CASES[CASE_ID]
    rows = [
        {"case": CASE_ID, "rep": 1, "answer": case["reference"]},
        {"case": CASE_ID, "rep": 2, "answer": case["known_wrong"]["answer"]},
        {"case": CASE_ID, "rep": 3, "error": "timeout"},
    ]
    (tmp_path / "answers.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(sys, "argv", ["run_benchmark.py", "--score-only", str(tmp_path)])

    assert run_benchmark.main() == 0
    assert fake_claude.calls == []
    reference, wrong, errored = json.loads((tmp_path / "scores.json").read_text())
    assert (reference["passed"], reference["failures"]) == (True, [])
    assert wrong["passed"] is False and wrong["failures"]
    assert "passed" not in errored


def test_a_run_asks_each_case_once_per_rep_and_saves_answers(tmp_path, monkeypatch, fake_claude):
    case = CASES[CASE_ID]
    fake_claude.reply(case["reference"], result={"total_cost_usd": 0.0})
    monkeypatch.setattr(run_benchmark, "EVALS", tmp_path)
    monkeypatch.setattr(sys, "argv", ["run_benchmark.py", "--case", CASE_ID, "--reps", "2", "--model", "sonnet"])

    assert run_benchmark.main() == 0
    assert [c[0][2] for c in fake_claude.calls] == [case["prompt"]] * 2
    assert all(c[0][-2:] == ["--model", "sonnet"] for c in fake_claude.calls)
    (run_dir,) = (tmp_path / "runs").iterdir()
    answers = [json.loads(line) for line in (run_dir / "answers.jsonl").read_text().splitlines()]
    assert [(a["case"], a["rep"]) for a in answers] == [(CASE_ID, 1), (CASE_ID, 2)]
    assert all(r["passed"] for r in json.loads((run_dir / "scores.json").read_text()))
