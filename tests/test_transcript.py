"""FR8 cGPA and FR15 transcript."""
from unittest.mock import patch

from fakes import NOUR_COURSES, no_badge_db      # noqa: F401  (fixture)
from models.transcript import Transcript, semester_sort_key

RETAKE = [
    {"enrollment_id": 1, "course_id": "CSAI 151", "title": "OOP", "credit_hours": 3,
     "semester": "Fall 2025", "grade": "F"},
    {"enrollment_id": 2, "course_id": "CSAI 151", "title": "OOP", "credit_hours": 3,
     "semester": "Spring 2026", "grade": "B"},
    {"enrollment_id": 3, "course_id": "MATH 103", "title": "Calculus", "credit_hours": 3,
     "semester": "Fall 2025", "grade": "A"},
]


def test_semesters_sort_in_time_order():
    names = ["Fall 2026", "Spring 2026", "Fall 2025"]
    assert sorted(names, key=semester_sort_key) == ["Fall 2025", "Spring 2026", "Fall 2026"]


@patch("models.transcript.query_all", return_value=NOUR_COURSES)
def test_cgpa_over_two_semesters(mock_query):
    # (9.9 + 3.4 + 12.0 + 11.1) / 11 hours = 36.4 / 11 = 3.31
    assert Transcript(2).calculateCGPA() == 3.31
    assert Transcript(2).getSemesters() == ["Fall 2025", "Spring 2026"]


@patch("models.transcript.query_all", return_value=RETAKE)
def test_retaken_course_uses_the_latest_attempt(mock_query):
    t = Transcript(2)
    # cGPA counts B (not the old F): (B 3.0 x 3 + A 4.0 x 3) / 6 = 3.50
    assert t.calculateCGPA() == 3.5
    # the old semester still shows its own F: (F 0 x 3 + A 4 x 3) / 6 = 2.00
    assert t.calculateSemesterGPA("Fall 2025") == 2.0
    # hours earned: the retaken course counts once
    assert t.getTotalHours() == 6
    old_attempt = t.getBlocks()[0]["courses"][0]
    assert old_attempt["course_id"] == "CSAI 151" and old_attempt["retaken"] is True


@patch("models.transcript.query_all", return_value=NOUR_COURSES)
def test_transcript_page_uses_the_session_id_not_the_url(mock_query, student_client, no_badge_db):
    response = student_client.get("/transcript?student_id=3&user_id=3")
    assert response.status_code == 200
    assert b"Fall 2025" in response.data and b"3.31" in response.data
    assert mock_query.call_args[0][1] == (2,)        # session user id (Nour), not 3


def test_transcript_needs_login_and_a_student(client, admin_client):
    assert client.get("/transcript").status_code == 302          # sent to /login
    assert admin_client.get("/transcript").status_code == 403


@patch("models.transcript.query_all", return_value=NOUR_COURSES)
def test_grades_page_shows_latest_semester_and_rejects_unknown_one(
        mock_query, student_client, no_badge_db):
    page = student_client.get("/grades")
    assert page.status_code == 200 and b"Spring 2026" in page.data and b"3.85" in page.data
    assert student_client.get("/grades?semester=Fall 2025").status_code == 200
    assert student_client.get("/grades?semester=Nope 1999").status_code == 404


@patch("models.transcript.query_all", return_value=[])
def test_student_without_grades_sees_a_message(mock_query, student_client, no_badge_db):
    response = student_client.get("/grades")
    assert response.status_code == 200 and b"No completed courses yet" in response.data
