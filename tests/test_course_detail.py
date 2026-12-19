from types import SimpleNamespace
from unittest.mock import patch

from models.prerequisites import meets_min_grade


def _course():
    return SimpleNamespace(course_id=210, title="Algorithms", description="Sorting and graphs",
                           department="CS", credit_hours=3, is_elective=False)


SECTION = {"section_id": 901, "semester": "Fall 2026", "capacity": 30, "enrolled_count": 25,
           "seats_left": 5, "instructor_name": "Dr. Salma",
           "meetings": [{"day": "Sun", "start_time": "09:00:00", "end_time": "10:30:00", "location": "F1"}]}


@patch("controllers.course_controller.Course.get_sections", return_value=[SECTION])
@patch("controllers.course_controller.Prerequisite.get_prerequisite_details")
@patch("controllers.course_controller.Course.get_course_by_id")
def test_detail_shows_real_data_not_placeholders(mock_c, mock_p, mock_s, student_client):
    mock_c.return_value = _course()
    mock_p.return_value = [{"prereq_id": 110, "prereq_name": "Programming 1", "min_grade": "C"}]
    r = student_client.get("/courses/210")
    html = r.data.decode()
    assert r.status_code == 200
    assert "Algorithms" in html and "Programming 1" in html and "minimum grade C" in html
    assert "Dr. Salma" in html and "Sun 09:00–10:30 (F1)" in html and "5 / 30" in html
    assert "prereq_name" not in html and "instructor_name" not in html and "seats_left" not in html
    assert 'href="/courses/110"' in html
    assert 'href="/courses/210/sections"' in html


@patch("controllers.course_controller.Course.get_sections", return_value=[])
@patch("controllers.course_controller.Prerequisite.get_prerequisite_details", return_value=[])
@patch("controllers.course_controller.Course.get_course_by_id")
def test_detail_without_prerequisites_or_sections(mock_c, mock_p, mock_s, student_client):
    mock_c.return_value = _course()
    html = student_client.get("/courses/210").data.decode()
    assert "No prerequisites" in html and "No sections are offered" in html


@patch("controllers.course_controller.Course.get_course_by_id", return_value=None)
def test_unknown_course_gives_404_page(mock_c, student_client):
    r = student_client.get("/courses/99999")
    assert r.status_code == 404 and b"Course not found" in r.data and b"Traceback" not in r.data


def test_detail_requires_login(client):
    r = client.get("/courses/210")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_minimum_grade_uses_a_stable_order():
    assert meets_min_grade("A", "B") is True
    assert meets_min_grade("B", "B") is True
    assert meets_min_grade("C", "B") is False
    assert meets_min_grade("F", "D") is False
    assert meets_min_grade("B", None) is True and meets_min_grade("F", None) is False
    assert meets_min_grade(None, "C") is False