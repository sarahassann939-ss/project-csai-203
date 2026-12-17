"""Notification model (FR20): messages shown to a student, e.g. "grade updated".

MODEL layer: SQL and business rules only, nothing about HTML or HTTP.
Every method receives `db` (an open MySQL connection) so that a notification
can be saved in the SAME transaction as the grade that caused it.
"""
from datetime import datetime

from models.registration_models import query, execute


class Notification:
    @staticmethod
    def create(db, student_id, course_id, message):
        """Save a new notification. The caller commits.

        Signature used by the rest of the team:
            Notification.create(db, student_id, course_id, message)
        """
        execute(db, """
            INSERT INTO notifications (student_id, course_id, message)
            VALUES (%s, %s, %s)""", (student_id, course_id, message))

    @staticmethod
    def gradeMessage(course_id, title, grade, updated, when=None):
        """Text for a grade notification: course name, new grade and the date."""
        when = when or datetime.now()
        verb = 'updated' if updated else 'added'
        return f"Your grade in {course_id} ({title}) was {verb}: {grade} ({when:%d %b %Y})"

    @staticmethod
    def listForStudent(db, student_id):
        """The student's own notifications, newest first."""
        return query(db, """
            SELECT notification_id, course_id, message, created_at, is_read
            FROM notifications
            WHERE student_id = %s
            ORDER BY created_at DESC, notification_id DESC""", (student_id,))

    @staticmethod
    def unreadCount(db, student_id):
        rows = query(db, """
            SELECT COUNT(*) AS total FROM notifications
            WHERE student_id = %s AND is_read = FALSE""", (student_id,))
        return rows[0]['total'] if rows else 0

    @staticmethod
    def markRead(db, notification_id, student_id):
        """Mark one notification as read. Only the OWNER can do this.

        Returns False when the notification does not exist or belongs to
        another student, so nobody can touch someone else's notifications.
        """
        owned = query(db, """
            SELECT notification_id FROM notifications
            WHERE notification_id = %s AND student_id = %s""",
            (notification_id, student_id))
        if not owned:
            return False
        execute(db, """
            UPDATE notifications SET is_read = TRUE
            WHERE notification_id = %s AND student_id = %s""",
            (notification_id, student_id))
        return True
