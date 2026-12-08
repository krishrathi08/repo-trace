import pytest

from grading.grader import DocumentGrade, aggregate_grades


def grades(*values):
    return [DocumentGrade(grade=v) for v in values]


def test_any_correct_wins():
    assert aggregate_grades(grades("incorrect", "correct", "ambiguous")) == "correct"


def test_ambiguous_beats_incorrect():
    assert aggregate_grades(grades("incorrect", "ambiguous")) == "ambiguous"


def test_all_incorrect():
    assert aggregate_grades(grades("incorrect", "incorrect")) == "incorrect"


def test_empty_is_incorrect():
    assert aggregate_grades([]) == "incorrect"


def test_invalid_grade_rejected():
    with pytest.raises(ValueError):
        DocumentGrade(grade="maybe")
