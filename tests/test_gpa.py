from unittest.mock import patch

from fakes import NOUR_COURSES
from models.transcript import Transcript, calculate_gpa


def test_gpa_known_example():
    assert calculate_gpa([{"grade": "A", "credit_hours": 3},
                          {"grade": "B", "credit_hours": 3}]) == 3.5


def test_gpa_is_weighted_by_credit_hours():
    assert calculate_gpa([{"grade": "A-", "credit_hours": 2},
                          {"grade": "B+", "credit_hours": 3}]) == 3.46


def test_failed_course_counts_as_zero_points():
    assert calculate_gpa([{"grade": "A", "credit_hours": 3},
                          {"grade": "F", "credit_hours": 3}]) == 2.0


def test_empty_semester_has_no_gpa_and_no_division_by_zero():
    assert calculate_gpa([]) is None


@patch("models.transcript.query_all", return_value=NOUR_COURSES)
def test_semester_gpa_from_the_database_rows(mock_query):
    assert Transcript(2).calculateSemesterGPA("Fall 2025") == 2.66
    assert Transcript(2).calculateSemesterGPA("Spring 2026") == 3.85
    assert Transcript(2).calculateSemesterGPA("Fall 2030") is None
