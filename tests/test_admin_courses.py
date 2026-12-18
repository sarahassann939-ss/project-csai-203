from unittest.mock import patch
import pytest
from models.admin import CourseAdmin


def test_add_course_needs_all_fields():
    with pytest.raises(ValueError):
        CourseAdmin.add_course("", "Title", "desc", "CSAI", "3", False)


def test_credit_hours_must_be_a_number():
    with pytest.raises(ValueError):
        CourseAdmin.add_course("CSAI 300", "Title", "desc", "CSAI", "abc", False)


@patch("models.admin.CourseAdmin.get_course")
def test_duplicate_course_is_rejected(fake_get):
    fake_get.return_value = "exists"          
    with pytest.raises(ValueError):
        CourseAdmin.add_course("CSAI 201", "DS", "desc", "CSAI", "3", False)


@patch("models.admin.execute_query")
@patch("models.admin.CourseAdmin.get_course")
def test_new_course_is_saved(fake_get, fake_execute):
    fake_get.return_value = None              # مش موجود
    CourseAdmin.add_course("CSAI 300", "New", "desc", "CSAI", "3", False)
    assert fake_execute.called


@patch("models.admin.query_one")
@patch("models.admin.CourseAdmin.get_course")
def test_cannot_delete_course_with_students(fake_get, fake_query_one):
    fake_get.return_value = "exists"
    fake_query_one.return_value = {"n": 2}  
    with pytest.raises(ValueError):
        CourseAdmin.delete_course("CSAI 201")


@patch("models.admin.CourseAdmin.get_course")
def test_course_cannot_be_its_own_prerequisite(fake_get):
    fake_get.return_value = "exists"
    with pytest.raises(ValueError):
        CourseAdmin.add_prerequisite("CSAI 201", "CSAI 201", "C-")


def test_student_cannot_open_admin_courses(student_client):
    assert student_client.get("/admin/courses").status_code == 403


def test_admin_courses_requires_login(client):
    assert client.get("/admin/courses").status_code == 302