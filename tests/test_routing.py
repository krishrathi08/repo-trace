from types import SimpleNamespace

import pytest

from graph.routing import (
    MAX_CORRECTION_RETRIES,
    MAX_GUARDRAILS_RETRIES,
    route_after_classification,
    route_after_grading,
    route_after_guardrails,
    route_after_refine,
)


def qt(kind):
    return SimpleNamespace(query_type=kind)


def test_correct_grade_goes_to_rerank():
    assert route_after_grading({"overall_grade": "correct", "query_type": qt("repo_specific")}) == "rerank"


def test_correct_grade_without_classification_goes_to_rerank():
    assert route_after_grading({"overall_grade": "correct"}) == "rerank"


def test_correct_but_mixed_still_hits_web_search():
    assert route_after_grading({"overall_grade": "correct", "query_type": qt("mixed")}) == "web_search"


@pytest.mark.parametrize("grade", ["ambiguous", "incorrect", None])
def test_weak_retrieval_is_classified(grade):
    assert route_after_grading({"overall_grade": grade}) == "classify"


@pytest.mark.parametrize("kind", ["repo_specific", "mixed"])
def test_repo_related_queries_are_refined(kind):
    assert route_after_classification({"query_type": qt(kind)}) == "refine"


def test_general_query_goes_to_web():
    assert route_after_classification({"query_type": qt("general")}) == "web_search"


def test_missing_classification_goes_to_web():
    assert route_after_classification({}) == "web_search"


def test_refine_loops_back_until_cap():
    assert route_after_refine({"correction_retry_count": 0}) == "retrieve"
    assert route_after_refine({"correction_retry_count": MAX_CORRECTION_RETRIES - 1}) == "retrieve"


def test_refine_at_cap_falls_through_to_rerank():
    assert route_after_refine({"correction_retry_count": MAX_CORRECTION_RETRIES}) == "rerank"


def test_refine_at_cap_mixed_goes_to_web_first():
    state = {"correction_retry_count": MAX_CORRECTION_RETRIES, "query_type": qt("mixed")}
    assert route_after_refine(state) == "web_search"


def test_guardrails_pass_ends():
    assert route_after_guardrails({"guardrails_passed": True}) == "end"


def test_guardrails_fail_retries_then_ends():
    assert route_after_guardrails({"guardrails_passed": False, "guardrails_retry_count": 0}) == "generate"
    assert route_after_guardrails({"guardrails_passed": False, "guardrails_retry_count": MAX_GUARDRAILS_RETRIES}) == "end"
