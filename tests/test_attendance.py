from unittest.mock import patch
import pytest
from models.attendance import Attendance



def test_wrong_status_is_rejected():
    # LATE مش مسموحة، لازم PRESENT أو ABSENT
    with pytest.raises(ValueError):
        Attendance.record(None, 2, 1, "2026-12-20", "LATE")


def test_wrong_date_is_rejected():
    with pytest.raises(ValueError):
        Attendance.record(None, 2, 1, "abc", "PRESENT")


@patch("models.attendance.execute")
@patch("models.attendance.query")
def test_new_attendance_is_inserted(fake_query, fake_execute):
  
    fake_query.side_effect = [[{"enrollment_id": 1}], []]

    result = Attendance.record(None, 2, 1, "2026-12-20", "PRESENT")

    assert result == "recorded"


@patch("models.attendance.execute")
@patch("models.attendance.query")
def test_same_day_is_updated(fake_query, fake_execute):
  
    fake_query.side_effect = [[{"enrollment_id": 1}], [{"attendance_id": 7}]]

    result = Attendance.record(None, 2, 1, "2026-12-20", "ABSENT")

    assert result == "updated"


def test_percentage():
    row = {"section_id": 1, "semester": "Fall 2026",
           "course_id": "CSAI 201", "title": "Data Structures"}
    records = [
        {**row, "attendance_id": 1, "status": "PRESENT"},
        {**row, "attendance_id": 2, "status": "PRESENT"},
        {**row, "attendance_id": 3, "status": "PRESENT"},
        {**row, "attendance_id": 4, "status": "ABSENT"},
    ]

    summary = Attendance.getAttendanceSummary(records)

    assert summary[0]["percentage"] == 75


def test_must_login_first(client):
    response = client.get("/attendance")
    assert response.status_code == 302      


def test_student_cannot_open_admin_page(student_client):
    response = student_client.get("/admin/attendance")
    assert response.status_code == 403


def test_admin_cannot_open_student_page(admin_client):
    response = admin_client.get("/attendance")
    assert response.status_code == 403