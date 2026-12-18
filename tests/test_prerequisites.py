from unittest.mock import patch

from models.prerequisites import Prerequisite, meets_min_grade

PREREQ = [{"prereq_id": "CSAI 151", "prereq_name": "OOP", "min_grade": "C-"}]


def test_min_grade_rules():
    assert meets_min_grade("A", "C-") and meets_min_grade("C-", "C-")
    assert not meets_min_grade("F", "C-") and not meets_min_grade(None, "C-")


def _run(completed):
    with patch("models.prerequisites.query_all", side_effect=[PREREQ, completed]):
        return Prerequisite.get_missing(2, "CSAI 201")


def test_passed_prerequisite_is_satisfied():
    assert _run([{"course_id": "CSAI 151", "grade": "B"}]) == []


def test_failed_or_missing_prerequisite_is_reported():
    assert _run([{"course_id": "CSAI 151", "grade": "F"}]) == ["CSAI 151"]
    assert _run([]) == ["CSAI 151"]


def test_best_attempt_counts_after_a_retake():
    assert _run([{"course_id": "CSAI 151", "grade": "F"},
                 {"course_id": "CSAI 151", "grade": "B"}]) == []


def test_course_without_prerequisites_is_always_satisfied():
    with patch("models.prerequisites.query_all", return_value=[]):
        assert Prerequisite.is_satisfied(2, "CSAI 151") is True