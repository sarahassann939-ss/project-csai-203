"""Small fake database used by the unit tests (Lab 9 style: mock the data layer).

FakeDB records every SQL statement and returns canned answers, so the tests run
without MySQL. Each call to cursor.execute() consumes the next canned answer:
  - a list  -> the rows returned by fetchall() (SELECT)
  - an int  -> the rowcount of an INSERT/UPDATE
"""
from unittest.mock import patch

import pytest


class FakeCursor:
    def __init__(self, db):
        self.db = db
        self.rowcount = 0
        self._rows = []

    def execute(self, sql, params=None):
        self.db.executed.append((" ".join(sql.split()), params))
        item = self.db.results.pop(0) if self.db.results else []
        if isinstance(item, int):
            self.rowcount, self._rows = item, []
        else:
            self.rowcount, self._rows = 1, item

    def fetchall(self):
        return self._rows

    def close(self):
        pass


class FakeDB:
    def __init__(self, results=None):
        self.results = list(results or [])
        self.executed = []
        self.commits = 0
        self.rollbacks = 0
        self.closed = False

    def cursor(self, dictionary=False):
        return FakeCursor(self)

    def commit(self):
        self.commits += 1

    def rollback(self):
        self.rollbacks += 1

    def close(self):
        self.closed = True


def flashes(test_client):
    """The (category, message) flash messages waiting in the session."""
    with test_client.session_transaction() as s:
        return list(s.get("_flashes", []))


# Nour's completed courses from data/seed.sql (two semesters).
NOUR_COURSES = [
    {"enrollment_id": 1, "course_id": "CSAI 151", "title": "Object-Oriented Programming",
     "credit_hours": 3, "semester": "Spring 2026", "grade": "A"},
    {"enrollment_id": 2, "course_id": "MATH 103", "title": "Calculus for Computational Sciences",
     "credit_hours": 3, "semester": "Fall 2025", "grade": "B+"},
    {"enrollment_id": 3, "course_id": "PHYS 103", "title": "Physics 1",
     "credit_hours": 3, "semester": "Spring 2026", "grade": "A-"},
    {"enrollment_id": 4, "course_id": "SCH 163", "title": "Sustainability, Social and Ethical Issues in Computing",
     "credit_hours": 2, "semester": "Fall 2025", "grade": "C-"},
]


@pytest.fixture
def no_badge_db():
    """The navbar badge asks the database for the unread count on every page.
    In unit tests there is no database, so give it a fake one (0 unread)."""
    with patch("controllers.notification_controller.get_db_connection",
               side_effect=lambda: FakeDB([[{"total": 0}]])):
        yield
