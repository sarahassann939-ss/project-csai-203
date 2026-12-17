"""FR3 registration period, FR9 capacity and FR11 credit hour limits."""
from unittest.mock import patch

from app import app
from fakes import FakeDB, flashes
from models.registration_models import CreditHourCalculator, Section


def test_credit_hours_inside_12_to_18_give_no_warning():
    for total in (12, 15, 18):
        assert CreditHourCalculator.checkLimits(total) == ""


def test_credit_hours_outside_the_limits_give_a_warning():
    for total in (0, 11, 19):
        assert "between 12 and 18" in CreditHourCalculator.checkLimits(total)


def test_full_section_has_no_available_seat():
    assert Section.hasAvailableSeat({"enrolled_count": 59, "capacity": 60}) is True
    assert Section.hasAvailableSeat({"enrolled_count": 60, "capacity": 60}) is False


def test_closed_period_blocks_adding_a_course(student_client, monkeypatch):
    monkeypatch.setitem(app.config, "REGISTRATION_OPEN", False)
    with patch("controllers.registration_controller.get_db_connection") as db:
        response = student_client.post("/registration/add/5")
    assert response.status_code == 302
    db.assert_not_called()                           # stopped before touching the database
    assert any("closed" in message for _, message in flashes(student_client))


def test_closed_period_blocks_removing_a_course(student_client, monkeypatch):
    monkeypatch.setitem(app.config, "REGISTRATION_OPEN", False)
    with patch("controllers.registration_controller.get_db_connection") as db:
        response = student_client.post("/registration/remove/5")
    assert response.status_code == 302
    db.assert_not_called()
    assert any("closed" in message for _, message in flashes(student_client))


def test_open_period_runs_the_normal_registration_checks(student_client, monkeypatch):
    monkeypatch.setitem(app.config, "REGISTRATION_OPEN", True)
    fake = FakeDB([[]])                              # Section.find finds nothing
    with patch("controllers.registration_controller.get_db_connection", return_value=fake):
        student_client.post("/registration/add/999")
    assert ("danger", "Section not found.") in flashes(student_client)
    assert fake.closed                               # connection is always closed
