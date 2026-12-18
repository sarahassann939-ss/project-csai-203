import pytest

from app import app as flask_app


@pytest.fixture
def app():
    flask_app.config.update(TESTING=True, SECRET_KEY="test", REGISTRATION_OPEN=True)
    return flask_app


@pytest.fixture
def client(app):
    return app.test_client()


def _logged_in(app, user_id, name, role):
    c = app.test_client()
    with c.session_transaction() as s:
        s["user_id"], s["name"], s["user_role"] = user_id, name, role
    return c


@pytest.fixture
def student_client(app):
    return _logged_in(app, 2, "Nour Walid", "student")


@pytest.fixture
def admin_client(app):
    return _logged_in(app, 1, "Admin", "admin")