"""Tests for the ablation analysis: bootstrap CIs and the RESULTS.md tables."""

import json
import sys
from pathlib import Path

import yaml

from ablation import analyze
from conftest import table_row

ANSWERS = yaml.safe_load((Path(__file__).parent / "ablation_answers.yaml").read_text())


def test_bootstrap_ci_of_nothing_is_empty():
    assert analyze.bootstrap_ci([]) == (None, None)


def test_bootstrap_ci_of_a_constant_is_that_constant():
    assert analyze.bootstrap_ci([0.5] * 10) == (0.5, 0.5)


def test_bootstrap_ci_brackets_the_mean_and_is_repeatable():
    values = [0.0, 0.25, 0.5, 0.75, 1.0] * 4
    lo, hi = analyze.bootstrap_ci(values)
    assert lo < 0.5 < hi
    assert analyze.bootstrap_ci(values) == (lo, hi)


def test_fmt():
    assert analyze.fmt(None) == "—"
    assert analyze.fmt(0.5) == "0.500"


def _score(correctness, forbidden=()):
    return {"correctness": correctness, "facts_supported": [], "forbidden": list(forbidden),
            "strict": correctness == 1.0 and not forbidden}


def _analyze(run_dir, monkeypatch, rows, *flags):
    (run_dir / "raw.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    monkeypatch.setattr(sys, "argv", ["analyze", str(run_dir), *flags])
    analyze.main()
    return (run_dir / "RESULTS.md").read_text()


def test_results_average_reps_per_question_and_pair_against_full(tmp_path, monkeypatch, capsys):
    rows = [
        {"variant": "no_labels", "question": "F-01", "rep": 1, "answer": "a", "score": _score(0.5)},
        {"variant": "no_labels", "question": "F-01", "rep": 2, "answer": "a", "score": _score(0.0)},
        {"variant": "no_labels", "question": "S-01", "rep": 1, "answer": "a", "score": _score(0.0, ["claim"])},
        {"variant": "no_labels", "question": "S-02", "rep": 1, "error": "timeout"},
        {"variant": "full", "question": "F-01", "rep": 1, "answer": "a", "score": _score(1.0)},
        {"variant": "full", "question": "F-01", "rep": 2, "answer": "a", "score": _score(1.0)},
        {"variant": "full", "question": "S-01", "rep": 1, "answer": "a", "score": _score(1.0)},
    ]
    report = _analyze(tmp_path, monkeypatch, rows)

    assert report == capsys.readouterr().out, "RESULTS.md and the printed report match"
    assert "6 scored answers, 1 errors" in report
    assert report.index("| full |") < report.index("| no_labels |"), "full is listed first"
    assert table_row(report, "full", "2") == ["full", "2", "1.000", "1.000–1.000", "1.000", "0.000"]
    # no_labels: F-01 averages to 0.25 over two reps, S-01 is 0.0 with a forbidden claim,
    # and the errored S-02 is left out rather than scored as wrong.
    assert table_row(report, "no_labels", "2") == ["no_labels", "2", "0.125", "0.000–0.250", "0.000", "0.500"]
    assert table_row(report, "no_labels", "all") == ["no_labels", "all", "2", "-0.875", "-1.000–-0.750"]
    assert table_row(report, "no_labels", "fact") == ["no_labels", "fact", "1", "-0.750", "-0.750–-0.750"]
    assert table_row(report, "no_labels", "state") == ["no_labels", "state", "1", "-1.000", "-1.000–-1.000"]


def test_rescore_replaces_saved_scores_with_the_current_scorer(tmp_path, monkeypatch):
    rows = [
        # Saved scores that the current scorer disagrees with.
        {"variant": "full", "question": "F-02", "rep": 1, "answer": ANSWERS["F-02"]["right"], "score": _score(0.0)},
        {"variant": "no_labels", "question": "F-02", "rep": 1, "answer": ANSWERS["F-02"]["wrong"], "score": _score(1.0)},
    ]
    saved = _analyze(tmp_path, monkeypatch, rows)
    assert table_row(saved, "full", "1")[2] == "0.000"

    rescored = _analyze(tmp_path, monkeypatch, rows, "--rescore")
    assert table_row(rescored, "full", "1")[2] == "1.000"
    assert table_row(rescored, "no_labels", "1")[2] == "0.000"
    assert table_row(rescored, "no_labels", "all")[3] == "-1.000"
