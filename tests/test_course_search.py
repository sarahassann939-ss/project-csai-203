from types import SimpleNamespace
from unittest.mock import patch

from models.course_search import CourseSearch


def _course(cid=1, title="Databases", elective=False):
    return SimpleNamespace(course_id=cid, title=title, description="About data",
                           department="CS", credit_hours=3, is_elective=elective)


@patch("controllers.course_controller.Course.get_department", return_value=["CS", "MATH"])
@patch("controllers.course_controller.CourseSearch.search_courses")
def test_search_passes_keyword_and_shows_results(mock_search, mock_dep, student_client):
    mock_search.return_value = [_course()]
    r = student_client.get("/courses?keyword=data")
    mock_search.assert_called_once_with("data", None, None)
    assert r.status_code == 200 and b"Databases" in r.data
    assert b'name="keyword"' in r.data and b'value="data"' in r.data


@patch("controllers.course_controller.Course.get_department", return_value=["CS", "MATH"])
@patch("controllers.course_controller.CourseSearch.search_courses", return_value=[])
def test_search_form_has_button_departments_and_no_placeholder_text(mock_search, mock_dep, student_client):
    r = student_client.get("/courses")
    assert b"Search</button>" in r.data
    assert b"enter keyword" not in r.data
    assert b">CS</option>" in r.data and b">MATH</option>" in r.data
    assert b"No courses found" in r.data


@patch("controllers.course_controller.Course.get_department", return_value=["CS"])
@patch("controllers.course_controller.CourseSearch.search_courses", return_value=[])
def test_department_and_elective_filters_reach_the_model(mock_search, mock_dep, student_client):
    student_client.get("/courses?keyword=&department=CS&elective=1")
    mock_search.assert_called_once_with("", "CS", True)


@patch("controllers.course_controller.Course.get_department", return_value=["CS"])
@patch("controllers.course_controller.Course.get_electives")
def test_electives_page_lists_electives(mock_el, mock_dep, student_client):
    mock_el.return_value = [_course(5, "Robotics", True)]
    r = student_client.get("/courses/electives")
    assert r.status_code == 200 and b"Robotics" in r.data and b"Elective" in r.data


def test_search_requires_login(client):
    r = client.get("/courses")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


@patch("models.course_search.query_all", return_value=[])
def test_model_builds_parameterised_sql_with_filters(mock_q):
    CourseSearch.search_courses("db", "CS", True)
    sql, params = mock_q.call_args[0]
    assert "department = %s" in sql and "is_elective = %s" in sql
    assert params[0] == "%db%" and "CS" in params and True in params
    assert "db" not in sql  # user input is never concatenated into the SQL


@patch("models.course_search.query_all", return_value=[])
def test_model_does_not_filter_electives_when_none(mock_q):
    CourseSearch.search_courses("db")
    assert "is_elective" not in mock_q.call_args[0][0]