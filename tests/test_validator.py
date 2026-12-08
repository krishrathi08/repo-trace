from guardrail.validator import build_guarded_generation_guard

SOURCES = {"src/router.py", "https://example.com/docs"}


def run(text):
    return build_guarded_generation_guard().validate(text, metadata={"valid_sources": SOURCES})


def test_valid_internal_and_web_citations_pass():
    assert run("Routes intents [Internal: src/router.py] per [Web: https://example.com/docs].").validation_passed


def test_fabricated_internal_citation_fails():
    assert not run("It caches results [Internal: src/cache.py].").validation_passed


def test_fabricated_web_citation_fails():
    assert not run("See [Web: https://example.com/fake].").validation_passed


def test_answer_without_citations_passes():
    assert run("The context does not contain enough information.").validation_passed


def test_whitespace_inside_citation_is_ignored():
    assert run("[Internal:   src/router.py ]").validation_passed
