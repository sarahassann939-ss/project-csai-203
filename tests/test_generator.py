from unittest.mock import patch
import pytest
from models.schedule import Schedule


def make_section(section_id, course_id, day):
    # سكشن وهمي معاده من 10 لـ 12 في يوم واحد
    return {"section_id": section_id, "course_id": course_id,
            "meetings": [{"day": day, "start_time": "10:00:00",
                          "end_time": "12:00:00"}]}


def test_no_courses_selected():
    with pytest.raises(ValueError):
        Schedule.generateTimetables(None, 2, [], "Fall 2026")


def test_too_many_courses():
    courses = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]   # الحد 6
    with pytest.raises(ValueError):
        Schedule.generateTimetables(None, 2, courses, "Fall 2026")


@patch("models.schedule.Prerequisite.get_missing")
@patch("models.schedule.Schedule._registered_sections")
def test_missing_prerequisite(fake_registered, fake_missing):
    fake_registered.return_value = []
    fake_missing.return_value = ["CSAI 151"]
    with pytest.raises(ValueError):
        Schedule.generateTimetables(None, 2, ["CSAI 201"], "Fall 2026")


@patch("models.schedule.Schedule._sections_for_course")
@patch("models.schedule.Prerequisite.get_missing")
@patch("models.schedule.Schedule._registered_sections")
def test_conflicting_sections_are_removed(fake_registered, fake_missing, fake_sections):
    fake_registered.return_value = []
    fake_missing.return_value = []
    course_a = [make_section(1, "A", "Sunday"), make_section(2, "A", "Tuesday")]
    course_b = [make_section(3, "B", "Sunday")]
    fake_sections.side_effect = [course_a, course_b]

    result = Schedule.generateTimetables(None, 2, ["A", "B"], "Fall 2026")
    assert len(result) == 1


def test_save_nothing_selected():
    with pytest.raises(ValueError):
        Schedule.save(None, 2, "Fall 2026", [])


def test_generator_requires_login(client):
    assert client.get("/schedule/generator").status_code == 302


def test_admin_cannot_open_generator(admin_client):
    assert admin_client.get("/schedule/generator").status_code == 403