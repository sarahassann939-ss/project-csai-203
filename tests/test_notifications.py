"""FR20 - grade entry by the admin creates a notification for the student."""
from datetime import datetime
from unittest.mock import patch

from fakes import FakeDB, flashes, no_badge_db      # noqa: F401  (fixture)
from models.notification import Notification

ENROLLMENT = {"enrollment_id": 5, "student_id": 2, "status": "REGISTERED", "grade": None,
              "course_id": "CSAI 201", "title": "Data Structures"}


def test_create_saves_the_notification_for_the_student():
    db = FakeDB()
    Notification.create(db, 2, "CSAI 201", "hello")
    sql, params = db.executed[0]
    assert sql.startswith("INSERT INTO notifications") and params == (2, "CSAI 201", "hello")


def test_grade_message_has_course_grade_and_date():
    when = datetime(2026, 12, 17)
    added = Notification.gradeMessage("CSAI 201", "Data Structures", "A", False, when)
    updated = Notification.gradeMessage("CSAI 201", "Data Structures", "B", True, when)
    assert "CSAI 201" in added and "added" in added and "A" in added and "17 Dec 2026" in added
    assert "updated" in updated


def test_unread_count():
    assert Notification.unreadCount(FakeDB([[{"total": 3}]]), 2) == 3


def test_mark_read_works_only_for_the_owner():
    others = FakeDB([[]])                      # SELECT finds nothing for this student
    assert Notification.markRead(others, 9, 2) is False
    assert len(others.executed) == 1           # no UPDATE was sent

    mine = FakeDB([[{"notification_id": 9}], 1])
    assert Notification.markRead(mine, 9, 2) is True
    assert mine.executed[1][0].startswith("UPDATE notifications SET is_read = TRUE")


def test_saving_a_grade_creates_one_notification(admin_client):
    db = FakeDB([[dict(ENROLLMENT)], 1, 1])    # SELECT enrollment, UPDATE, INSERT
    with patch("controllers.admin_controller.get_db_connection", return_value=db):
        response = admin_client.post("/admin/grades/5", data={"grade": "A", "section_id": "1"})
    assert response.status_code == 302
    inserts = [e for e in db.executed if e[0].startswith("INSERT INTO notifications")]
    assert len(inserts) == 1 and inserts[0][1][0] == 2          # student 2 is notified
    assert "added" in inserts[0][1][2] and db.commits == 1


def test_changing_a_grade_says_updated(admin_client):
    graded = dict(ENROLLMENT, status="COMPLETED", grade="B")
    db = FakeDB([[graded], 1, 1])
    with patch("controllers.admin_controller.get_db_connection", return_value=db):
        admin_client.post("/admin/grades/5", data={"grade": "A"})
    assert "updated" in [e for e in db.executed if e[0].startswith("INSERT")][0][1][2]


def test_same_grade_again_sends_no_notification(admin_client):
    graded = dict(ENROLLMENT, status="COMPLETED", grade="A")
    db = FakeDB([[graded]])
    with patch("controllers.admin_controller.get_db_connection", return_value=db):
        admin_client.post("/admin/grades/5", data={"grade": "A"})
    assert not [e for e in db.executed if e[0].startswith("INSERT")] and db.commits == 0


def test_invalid_grade_is_rejected(admin_client):
    db = FakeDB()
    with patch("controllers.admin_controller.get_db_connection", return_value=db):
        admin_client.post("/admin/grades/5", data={"grade": "Z"})
    assert db.executed == [] and db.commits == 0
    assert ("danger", "Invalid grade.") in flashes(admin_client)


def test_dropped_enrollment_cannot_be_graded(admin_client):
    db = FakeDB([[dict(ENROLLMENT, status="DROPPED")]])
    with patch("controllers.admin_controller.get_db_connection", return_value=db):
        admin_client.post("/admin/grades/5", data={"grade": "A"})
    assert db.commits == 0 and db.rollbacks == 1
    assert ("danger", "Cannot grade a dropped enrollment.") in flashes(admin_client)


def test_student_cannot_use_the_admin_grade_pages(student_client):
    assert student_client.get("/admin/grades").status_code == 403
    assert student_client.post("/admin/grades/5", data={"grade": "A"}).status_code == 403


def test_student_cannot_mark_another_students_notification(student_client):
    with patch("controllers.notification_controller.get_db_connection",
               side_effect=lambda: FakeDB([[]])):
        assert student_client.post("/notifications/9/read").status_code == 404


def test_notifications_page_lists_messages(student_client):
    rows = [{"notification_id": 1, "course_id": "CSAI 201", "is_read": False,
             "message": "Your grade in CSAI 201 was added: A",
             "created_at": datetime(2026, 12, 17, 10, 0)}]
    with patch("controllers.notification_controller.get_db_connection",
               side_effect=lambda: FakeDB([rows, [{"total": 1}]])):
        page = student_client.get("/notifications")
    assert page.status_code == 200 and b"was added: A" in page.data
