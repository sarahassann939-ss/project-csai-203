
import re
from pathlib import Path
from unittest.mock import patch

import pytest
from werkzeug.security import generate_password_hash, check_password_hash

from app import app as flask_app
from models.user import User

ROOT = Path(__file__).resolve().parent.parent
PUBLIC_ENDPOINTS = {"static", "auth.login", "health"}


def _sample_url(rule):
    return re.sub(r"<[^>]+>", "1", rule.rule)


def _get_rules(prefix=None):
    rules = []
    for rule in flask_app.url_map.iter_rules():
        if "GET" not in rule.methods or rule.endpoint in PUBLIC_ENDPOINTS:
            continue
        if prefix and not rule.rule.startswith(prefix):
            continue
        rules.append(rule)
    return rules


@pytest.mark.parametrize("rule", _get_rules(), ids=lambda r: r.rule)
def test_every_protected_route_redirects_anonymous_users(client, rule):
    r = client.get(_sample_url(rule))
    assert r.status_code == 302 and "/login" in r.headers["Location"]


@pytest.mark.parametrize("rule", _get_rules("/admin"), ids=lambda r: r.rule)
def test_students_get_403_on_every_admin_route(student_client, rule):
    assert student_client.get(_sample_url(rule)).status_code == 403


@patch("models.user.User.get_user_by_email")
def test_wrong_password_is_rejected_and_hash_is_stored(mock_get, client):
    stored = generate_password_hash("RightPass1")
    mock_get.return_value = User(1, "A", "a@x.com", stored, "student")
    assert stored != "RightPass1" and check_password_hash(stored, "RightPass1")
    r = client.post("/login", data={"email": "a@x.com", "password": "WrongPass"})
    assert r.status_code == 401
    with client.session_transaction() as s:
        assert "user_id" not in s


@patch("controllers.course_controller.Course.get_course_by_id", side_effect=Exception("db password leaked"))
def test_server_error_page_hides_details(mock_get, student_client, monkeypatch):
    monkeypatch.setitem(flask_app.config, "PROPAGATE_EXCEPTIONS", False)
    r = student_client.get("/courses/1")
    assert r.status_code == 500
    assert b"Something went wrong" in r.data
    assert b"Traceback" not in r.data and b"db password leaked" not in r.data


def test_env_file_is_never_committed_or_packaged():
    assert ".env" in (ROOT / ".gitignore").read_text().splitlines()
    assert ".env" in (ROOT / ".dockerignore").read_text().splitlines()
    assert not (ROOT / ".env").exists(), "remove .env before committing / zipping"


def test_debug_is_off_by_default():
    assert flask_app.config["DEBUG"] is False