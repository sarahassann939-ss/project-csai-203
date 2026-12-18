from unittest.mock import patch
from models.schedule import Schedule




@patch("models.schedule.query")
def test_overlapping_times_is_conflict(fake_query):
    new = [{"day": "Sunday", "start_time": "10:00:00", "end_time": "12:00:00"}]
    old = [{"day": "Sunday", "start_time": "11:00:00", "end_time": "13:00:00"}]
    fake_query.side_effect = [new, old]

    assert Schedule.hasConflict(None, 2, 1) is True


@patch("models.schedule.query")
def test_different_days_no_conflict(fake_query):
    new = [{"day": "Sunday", "start_time": "10:00:00", "end_time": "12:00:00"}]
    old = [{"day": "Monday", "start_time": "10:00:00", "end_time": "12:00:00"}]
    fake_query.side_effect = [new, old]

    assert Schedule.hasConflict(None, 2, 1) is False


@patch("models.schedule.query")
def test_back_to_back_is_not_conflict(fake_query):
    new = [{"day": "Sunday", "start_time": "12:00:00", "end_time": "14:00:00"}]
    old = [{"day": "Sunday", "start_time": "10:00:00", "end_time": "12:00:00"}]
    fake_query.side_effect = [new, old]

    assert Schedule.hasConflict(None, 2, 1) is False


@patch("models.schedule.query")
def test_no_registered_courses_no_conflict(fake_query):
    new = [{"day": "Sunday", "start_time": "10:00:00", "end_time": "12:00:00"}]
    fake_query.side_effect = [new, []]

    assert Schedule.hasConflict(None, 2, 1) is False