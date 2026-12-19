from unittest.mock import patch


@patch("controllers.student_services_controller.Instructor.get_all")
def test_office_hours(mock_all, student_client):
    mock_all.return_value = [{"name": "Dr. Test", "email": "t@x.com",
                              "office_hours": "Sun 10-12", "office_location": "F1"}]
    r = student_client.get("/office-hours")
    assert r.status_code == 200 and b"Dr. Test" in r.data
    assert b"Sun 10-12" in r.data and b"F1" in r.data and b"mailto:t@x.com" in r.data


@patch("controllers.student_services_controller.Instructor.get_all")
def test_office_hours_lists_every_instructor(mock_all, student_client):
    mock_all.return_value = [{"name": f"Dr. {n}", "email": f"{n}@x.com",
                              "office_hours": "Mon 1-2", "office_location": "B2"} for n in "ABC"]
    html = student_client.get("/office-hours").data.decode()
    assert all(f"Dr. {n}" in html for n in "ABC")


def test_office_hours_redirects_anonymous_to_login(client):
    r = client.get("/office-hours")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


@patch("controllers.student_services_controller.AcademicAdvisor.get_for_student")
def test_student_sees_own_advisor_using_session_id(mock_get, student_client):
    mock_get.return_value = {"advisor_id": 9, "name": "Dr. Mona", "email": "mona@uni.edu"}
    r = student_client.get("/advisor")
    mock_get.assert_called_once_with(2)  # the id of the logged-in student (from the session)
    assert r.status_code == 200 and b"Dr. Mona" in r.data and b"mailto:mona@uni.edu" in r.data


@patch("controllers.student_services_controller.AcademicAdvisor.get_for_student", return_value=None)
def test_student_without_advisor_sees_message(mock_get, student_client):
    r = student_client.get("/advisor")
    assert r.status_code == 200 and b"No academic advisor has been assigned" in r.data


def test_admin_gets_403_on_advisor_page(admin_client):
    r = admin_client.get("/advisor")
    assert r.status_code == 403 and b"permission" in r.data


def test_advisor_requires_login(client):
    r = client.get("/advisor")
    assert r.status_code == 302 and "/login" in r.headers["Location"]