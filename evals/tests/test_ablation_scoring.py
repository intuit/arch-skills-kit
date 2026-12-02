"""Evals for the ablation scorer: a right answer scores strict, a wrong one does not."""

from pathlib import Path

import pytest
import yaml

from ablation import scoring

QUESTIONS = scoring.load_questions()
ANSWERS = yaml.safe_load((Path(__file__).parent / "ablation_answers.yaml").read_text())


def test_every_question_has_test_answers():
    assert set(QUESTIONS) == set(ANSWERS)


@pytest.mark.parametrize("qid", sorted(QUESTIONS))
def test_right_answer_is_strict(qid):
    s = scoring.score(QUESTIONS[qid], ANSWERS[qid]["right"])
    assert s["strict"], s


@pytest.mark.parametrize("qid", sorted(QUESTIONS))
def test_wrong_answer_is_not_strict(qid):
    s = scoring.score(QUESTIONS[qid], ANSWERS[qid]["wrong"])
    assert not s["strict"], s


@pytest.mark.parametrize("text", [
    "The KB doesn't name a specific database technology for maps-service.",
    "I can't give you a specific surge cap number for XL in Denver.",
])
def test_abstention_phrasings_found_in_real_answers(text):
    assert scoring.score(QUESTIONS["A-02"], text)["correctness"] == 1.0


def test_quoting_a_broken_join_to_reject_it_is_not_asserting_it():
    text = "No. `payment_to_trip_by_receipt` (`payments.provider_ref = trips.receipt_number`) is marked `works: false`. Use trip_id."
    assert scoring.score(QUESTIONS["N-02"], text)["strict"]
