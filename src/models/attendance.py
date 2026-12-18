
from datetime import date

from models.registration_models import query, execute


class Attendance:
    STATUSES = ('PRESENT', 'ABSENT')

    @staticmethod
    def getSectionStudents(db, section_id):
        """Return all registered students in a section."""

        return query(db, """
            SELECT e.student_id, u.name, u.email
            FROM enrollments e
            JOIN users u ON u.user_id = e.student_id
            WHERE e.section_id = %s
              AND e.status = 'REGISTERED'
            ORDER BY u.name
        """, (section_id,))

    @staticmethod
    def record(db, student_id, section_id, attendance_date, status):
        """Insert attendance or update an existing record."""

        if status not in Attendance.STATUSES:
            raise ValueError(
                'Attendance status must be PRESENT or ABSENT.'
            )

        try:
            parsed_date = date.fromisoformat(str(attendance_date))
        except (TypeError, ValueError):
            raise ValueError('Enter a valid attendance date.')

        enrolled = query(db, """
            SELECT enrollment_id
            FROM enrollments
            WHERE student_id = %s
              AND section_id = %s
              AND status = 'REGISTERED'
        """, (student_id, section_id))

        if not enrolled:
            raise ValueError(
                'The student is not registered in this section.'
            )

        existing = query(db, """
            SELECT attendance_id
            FROM attendance
            WHERE student_id = %s
              AND section_id = %s
              AND date = %s
        """, (student_id, section_id, parsed_date))

        if existing:
            execute(db, """
                UPDATE attendance
                SET status = %s
                WHERE attendance_id = %s
            """, (status, existing[0]['attendance_id']))

            return 'updated'

        execute(db, """
            INSERT INTO attendance
                (student_id, section_id, date, status)
            VALUES (%s, %s, %s, %s)
        """, (student_id, section_id, parsed_date, status))

        return 'recorded'

    @staticmethod
    def getStudentRecords(db, student_id):
        """Return attendance records for a student."""

        return query(db, """
            SELECT s.section_id, s.semester,
                   c.course_id, c.title,
                   a.attendance_id, a.date, a.status
            FROM enrollments e
            JOIN sections s ON s.section_id = e.section_id
            JOIN courses c ON c.course_id = s.course_id
            LEFT JOIN attendance a
              ON a.student_id = e.student_id
             AND a.section_id = e.section_id
            WHERE e.student_id = %s
              AND e.status = 'REGISTERED'
            ORDER BY s.semester DESC, c.course_id, a.date
        """, (student_id,))

    @staticmethod
    def getAttendanceSummary(records):
        """Calculate attendance summary for each section."""

        summary = {}

        for row in records:
            key = row['section_id']

            if key not in summary:
                summary[key] = {
                    'section_id': key,
                    'course_id': row['course_id'],
                    'title': row['title'],
                    'semester': row['semester'],
                    'present': 0,
                    'absent': 0,
                    'total': 0
                }

            if row['attendance_id'] is not None:
                summary[key]['total'] += 1

                if row['status'] == 'PRESENT':
                    summary[key]['present'] += 1
                else:
                    summary[key]['absent'] += 1

        for item in summary.values():
            if item['total'] > 0:
                item['percentage'] = (
                    item['present'] / item['total'] * 100
                )
            else:
                item['percentage'] = 0

        return list(summary.values())
