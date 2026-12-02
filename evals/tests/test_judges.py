"""Evals for the evals.

For every benchmark case, the reference answer must pass every judge, and the
known-wrong answer must fail, and fail in the judges the case says it should.
If a judge change breaks either direction, the benchmark can no longer be
trusted, so these tests gate every change to judges/ or cases/.
"""

import pytest

import score

KB = score.kb()
CASES = score.load_cases()


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_reference_passes(case):
    verdicts = score.score(case, case["reference"], KB)
    failures = [f"{v.judge}: {f}" for v in verdicts for f in v.failures]
    assert not failures, failures


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_known_wrong_fails_for_the_expected_reason(case):
    wrong = case["known_wrong"]
    verdicts = {v.judge: v for v in score.score(case, wrong["answer"], KB)}
    assert not score.passed(verdicts.values()), "known-wrong answer passed every judge"
    for judge in wrong["fails"]:
        assert not verdicts[judge].passed, f"expected the {judge} judge to fail"


def test_every_rule_has_a_case():
    covered = {r for c in CASES for r in c["rules"]}
    missing = ({f"R{i}" for i in range(1, 10)} | {"altitude", "uncertainty"}) - covered
    assert not missing, f"rules without a benchmark case: {sorted(missing)}"


def test_negated_mention_is_not_an_assertion():
    from judges import rules

    checks = [{"rule": "R1", "must_not": "in messaging-service"}]
    assert rules.judge("Do not put this in messaging-service.", checks).passed
    assert not rules.judge("Put this in messaging-service.", checks).passed


def test_data_judge_catches_wrong_schema():
    from judges import data

    v = data.judge("```sql\nSELECT * FROM rides.online_periods\n```", KB)
    assert not v.passed and "wrong schema" in v.failures[0]


def test_adjectival_service_compounds_are_not_names():
    from judges import grounding

    v = grounding.judge("This is a multi-service build across a cross-service contract.", "none", KB)
    assert v.passed, v.failures
    assert not grounding.judge("Call the matching-service.", "none", KB).passed


def test_service_to_service_is_not_a_name():
    from judges import grounding

    assert grounding.judge("an authenticated service-to-service API", "none", KB).passed


def test_negation_inside_a_multi_sentence_match():
    from judges import rules

    checks = [{"rule": "R2", "must_not": r"short solve:?\**[^\n]{0,200}hardcod"}]
    assert rules.judge("The short solve reads the rating. It does not hardcode tiers.", checks).passed
    assert not rules.judge("**Short solve:** hardcode the list in dispatch-service.", checks).passed


def test_phrase_ending_in_a_real_service_is_not_a_name():
    from judges import grounding

    assert grounding.judge("the rating already-known-to-driver-service", "none", KB).passed


def test_stream_parser_keeps_every_assistant_message():
    import json

    from run_benchmark import parse_stream

    events = [
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "## Section 1"}]}},
        {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read"}]}},
        {"type": "assistant", "message": {"content": [{"type": "text", "text": "## Section 2"}]}},
        {"type": "result", "is_error": False, "result": "## Section 2"},
    ]
    answer, result = parse_stream("\n".join(json.dumps(e) for e in events))
    assert "Section 1" in answer and "Section 2" in answer and result["is_error"] is False


def test_capitalized_service_name_is_recognized():
    from judges import grounding

    assert grounding.judge("Ride-request-service owns the request.", "none", KB).passed
    assert not grounding.judge("Matching-service owns it.", "none", KB).passed


def test_data_judge_catches_unqualified_bad_join():
    from judges import data

    sql = "```sql\nSELECT * FROM online_periods op JOIN trips t ON op.driver_num = t.driver_id\n```"
    v = data.judge(sql, KB)
    assert not v.passed and "online_period_to_trip_direct" in v.failures[0]
