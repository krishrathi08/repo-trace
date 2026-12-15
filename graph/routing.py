"""Pure routing functions for the corrective-RAG graph.

Kept free of LLM and vector-store imports so they can be unit-tested offline.
"""

MAX_CORRECTION_RETRIES = 2
MAX_GUARDRAILS_RETRIES = 2


def _is_mixed(state: dict) -> bool:
    query_type = state.get("query_type")
    return query_type is not None and query_type.query_type == "mixed"


def route_after_grading(state: dict) -> str:
    if state.get("overall_grade") == "correct":
        if _is_mixed(state):
            return "web_search"
        return "rerank"
    return "classify"


def route_after_classification(state: dict) -> str:
    query_type = state.get("query_type")
    qt = query_type.query_type if query_type is not None else None

    if qt in ("repo_specific", "mixed"):
        return "refine"
    return "web_search"


def route_after_refine(state: dict) -> str:
    if state.get("correction_retry_count", 0) >= MAX_CORRECTION_RETRIES:
        if _is_mixed(state):
            return "web_search"
        return "rerank"
    return "retrieve"


def route_after_guardrails(state: dict) -> str:
    if state.get("guardrails_passed"):
        return "end"
    if state.get("guardrails_retry_count", 0) >= MAX_GUARDRAILS_RETRIES:
        return "end"
    return "generate"
