from types import SimpleNamespace
from unittest.mock import patch

from werkzeug.security import generate_password_hash

from models.user import User


def _user(role="student"):
    return SimpleNamespace(user_id=7, name="Sara", email="s@x.com", role=role)


def test_login_page_loads(client):
    r = client.get("/login")
    assert r.status_code == 200 and b"LOGIN" in r.data


@patch("controllers.auth_controller.User.authenticate", return_value=None)
def test_wrong_credentials_rejected(mock_auth, client):
    r = client.post("/login", data={"email": "a@x.com", "password": "bad"})
    assert r.status_code == 401
    assert b"Invalid email or password" in r.data
    with client.session_transaction() as s:
        assert "user_id" not in s


@patch("controllers.auth_controller.User.authenticate")
def test_login_sets_session_and_redirects(mock_auth, client):
    mock_auth.return_value = _user("admin")
    r = client.post("/login", data={"email": "s@x.com", "password": "ok"})
    assert r.status_code == 302 and r.headers["Location"].endswith("/dashboard")
    with client.session_transaction() as s:
        assert s["user_id"] == 7 and s["user_role"] == "admin"


def test_dashboard_requires_login(client):
    r = client.get("/dashboard")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


@patch("controllers.auth_controller.User.get_user_by_id", return_value=None)
def test_dashboard_unknown_user_shows_message_not_traceback(mock_get, student_client):
    r = student_client.get("/dashboard")
    assert r.status_code == 404
    assert b"User not found" in r.data and b"Traceback" not in r.data


def test_logout_clears_session(student_client):
    r = student_client.get("/logout")
    assert r.status_code == 302
    with student_client.session_transaction() as s:
        assert "user_id" not in s


@patch("models.user.User.get_user_by_email")
def test_authenticate_checks_hashed_password(mock_get):
    hashed = generate_password_hash("secret123")
    mock_get.return_value = User(1, "A", "a@x.com", hashed, "student")
    assert hashed != "secret123"
    assert User.authenticate("a@x.com", "secret123") is not None
    assert User.authenticate("a@x.com", "wrong") is None


def test_health_endpoint(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.get_json() == {"status": "ok"}


def test_login_required_works_with_and_without_parentheses():
    from flask import Flask
    from auth_utils import login_required
    app = Flask(__name__)
    app.secret_key = "x"
    app.add_url_rule("/a", "a", login_required(lambda: "a"))
    app.add_url_rule("/b", "b", login_required()(lambda: "b"))
    app.add_url_rule("/c", "c", login_required("student")(lambda: "c"))
    assert {"a", "b", "c"} <= set(app.view_functions)