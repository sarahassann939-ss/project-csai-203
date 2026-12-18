from datetime import timedelta
from unittest.mock import patch

import pytest

from fakes import FakeDB, flashes, no_badge_db

COURSE = {"course_id": "CSAI 201", "title": "Data Structures", "description": "d",
          "department": "CSAI", "credit_hours": 3, "is_elective": 0}
SECTION = {"section_id": 1, "semester": "Fall 2026", "capacity": 60, "enrolled_count": 18,
           "seats_left": 42, "instructor_name": "Dr. X",
           "meetings": [{"day": "Sunday", "start_time": timedelta(hours=10),
                         "end_time": timedelta(hours=12), "location": "G019-B"}]}


def test_login_page(client):
    assert client.get("/login").status_code == 200
    assert client.get("/").status_code == 302


def test_wrong_role_pages_are_forbidden(student_client, admin_client):
    assert student_client.get("/admin/grades").status_code == 403
    assert student_client.get("/admin/courses").status_code == 403
    assert admin_client.get("/registration").status_code == 403
    assert admin_client.get("/grades").status_code == 403
    assert admin_client.get("/notifications").status_code == 403


def test_course_detail_page_with_a_text_course_id(student_client, no_badge_db):
    with patch("models.course.query_one", return_value=COURSE), \
         patch("controllers.course_controller.Course.get_sections", return_value=[SECTION]), \
         patch("controllers.course_controller.Prerequisite.get_prerequisites",
               return_value=[{"prereq_id": "CSAI 151", "prereq_name": "OOP", "min_grade": "C-"}]):
        page = student_client.get("/courses/CSAI 201")
    assert page.status_code == 200
    assert b"CSAI 151" in page.data and b"10:00" in page.data and b"Dr. X" in page.data


def test_registration_page_renders_with_the_navbar_badge(student_client, no_badge_db):
    sections = [{"section_id": 1, "course_id": "CSAI 201", "title": "Data Structures",
                 "credit_hours": 3, "capacity": 60, "seats_left": 42, "instructor": "Dr. X",
                 "times": SECTION["meetings"], "missing": ["CSAI 151"], "taken": False}]
    with patch("controllers.registration_controller.get_db_connection", return_value=FakeDB()), \
         patch("controllers.registration_controller.CreditHourCalculator.calculateTotal", return_value=9), \
         patch("controllers.registration_controller.Section.listForStudent", return_value=sections), \
         patch("controllers.registration_controller.Enrollment.registered", return_value=[]):
        page = student_client.get("/registration")
    assert page.status_code == 200
    assert b"Missing (CSAI 151)" in page.data and b"between 12 and 18" in page.data
    assert b"10:00-12:00" in page.data


def test_missing_prerequisite_blocks_registration(student_client):
    section = {"section_id": 5, "course_id": "CSAI 203", "enrolled_count": 1, "capacity": 60}
    fake = FakeDB([[section], []])
    with patch("controllers.registration_controller.get_db_connection", return_value=fake), \
         patch("controllers.registration_controller.Prerequisite.get_missing", return_value=["CSAI 151"]):
        student_client.post("/registration/add/5")
    assert any("Missing prerequisites: CSAI 151" in m for _, m in flashes(student_client))
    assert fake.commits == 0


def test_full_section_blocks_registration(student_client):
    section = {"section_id": 6, "course_id": "CSAI 203", "enrolled_count": 60, "capacity": 60}
    fake = FakeDB([[section], []])
    with patch("controllers.registration_controller.get_db_connection", return_value=fake), \
         patch("controllers.registration_controller.Prerequisite.get_missing", return_value=[]):
        student_client.post("/registration/add/6")
    assert ("danger", "This section is full.") in flashes(student_client)


def test_successful_registration_commits(student_client):
    section = {"section_id": 5, "course_id": "CSAI 203", "enrolled_count": 1, "capacity": 60}
    fake = FakeDB([[section], [], [], [], 1, 1])
    with patch("controllers.registration_controller.get_db_connection", return_value=fake), \
         patch("controllers.registration_controller.Prerequisite.get_missing", return_value=[]):
        student_client.post("/registration/add/5")
    assert ("success", "Course registered.") in flashes(student_client)
    assert fake.commits == 1


def test_timetable_and_section_pages(student_client, no_badge_db):
    row = {"section_id": 1, "title": "Data Structures", "semester": "Fall 2026", "day": "Sunday",
           "start_time": timedelta(hours=10), "end_time": timedelta(hours=12), "location": "G019-B"}
    with patch("controllers.schedule_controller.get_db_connection", return_value=FakeDB()), \
         patch("controllers.schedule_controller.Schedule.getWeeklyTimetable", return_value=[row]):
        page = student_client.get("/schedule")
    assert page.status_code == 200 and b"10:00 - 12:00" in page.data


def test_admin_grade_entry_page(admin_client):
    sections = [{"section_id": 1, "course_id": "CSAI 201", "title": "Data Structures", "semester": "Fall 2026"}]
    students = [{"enrollment_id": 5, "status": "REGISTERED", "grade": None,
                 "name": "Nour Walid", "email": "n@x.edu"}]
    with patch("controllers.admin_controller.get_db_connection", return_value=FakeDB()), \
         patch("controllers.admin_controller.Section.listAll", return_value=sections), \
         patch("controllers.admin_controller.Enrollment.listForSection", return_value=students):
        assert b"choose a section" in admin_client.get("/admin/grades").data
        page = admin_client.get("/admin/grades?section_id=1")
        assert page.status_code == 200 and b"Nour Walid" in page.data
        assert admin_client.get("/admin/grades?section_id=99").status_code == 404