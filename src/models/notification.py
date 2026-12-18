from datetime import datetime

from models.registration_models import query, execute


class Notification:
    @staticmethod
    def create(db, student_id, course_id, message):
        execute(db, """
            INSERT INTO notifications (student_id, course_id, message)
            VALUES (%s, %s, %s)""", (student_id, course_id, message))

    @staticmethod
    def gradeMessage(course_id, title, grade, updated, when=None):
        when = when or datetime.now()
        verb = 'updated' if updated else 'added'
        return f"Your grade in {course_id} ({title}) was {verb}: {grade} ({when:%d %b %Y})"

    @staticmethod
    def listForStudent(db, student_id):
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
