from unittest.mock import patch

from fakes import no_badge_db


def test_dashboard_renders_for_a_logged_in_user(student_client, no_badge_db):
    user = {"user_id": 2, "name": "Nour Walid", "email": "n@x.edu", "role": "student"}
    with patch("controllers.auth_controller.User.get_user_by_id", return_value=user):
        response = student_client.get("/dashboard")
    assert response.status_code == 200


def test_dashboard_for_unknown_user_is_404(student_client, no_badge_db):
    with patch("controllers.auth_controller.User.get_user_by_id", return_value=None):
        response = student_client.get("/dashboard")
    assert response.status_code == 404