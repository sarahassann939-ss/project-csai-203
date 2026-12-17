"""FR7 - semester GPA. Known examples are calculated by hand in the comments."""
from unittest.mock import patch

from fakes import NOUR_COURSES
from models.transcript import Transcript, calculate_gpa


def test_gpa_known_example():
    # (A 4.0 x 3 + B 3.0 x 3) / 6 = 21 / 6 = 3.50
    assert calculate_gpa([{"grade": "A", "credit_hours": 3},
                          {"grade": "B", "credit_hours": 3}]) == 3.5


def test_gpa_is_weighted_by_credit_hours():
    # (A- 3.7 x 2 + B+ 3.3 x 3) / 5 = (7.4 + 9.9) / 5 = 3.46
    assert calculate_gpa([{"grade": "A-", "credit_hours": 2},
                          {"grade": "B+", "credit_hours": 3}]) == 3.46


def test_failed_course_counts_as_zero_points():
    # (A 4.0 x 3 + F 0.0 x 3) / 6 = 2.00
    assert calculate_gpa([{"grade": "A", "credit_hours": 3},
                          {"grade": "F", "credit_hours": 3}]) == 2.0


def test_empty_semester_has_no_gpa_and_no_division_by_zero():
    assert calculate_gpa([]) is None


@patch("models.transcript.query_all", return_value=NOUR_COURSES)
def test_semester_gpa_from_the_database_rows(mock_query):
    # Fall 2025: (B+ 3.3 x 3 + C- 1.7 x 2) / 5 = 13.3 / 5 = 2.66
    assert Transcript(2).calculateSemesterGPA("Fall 2025") == 2.66
    # Spring 2026: (A 4.0 x 3 + A- 3.7 x 3) / 6 = 23.1 / 6 = 3.85
    assert Transcript(2).calculateSemesterGPA("Spring 2026") == 3.85
    assert Transcript(2).calculateSemesterGPA("Fall 2030") is None
