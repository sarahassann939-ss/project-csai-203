from models.prerequisites import Prerequisite


def query(db, sql, params=()):
    cursor = db.cursor(dictionary=True)
    cursor.execute(sql, params)
    return cursor.fetchall()


def execute(db, sql, params=()):
    cursor = db.cursor()
    cursor.execute(sql, params)
    return cursor.rowcount


class Section:
    @staticmethod
    def find(db, section_id, semester):
        rows = query(db,
            "SELECT * FROM sections WHERE section_id = %s AND semester = %s",
            (section_id, semester))
        return rows[0] if rows else None

    @staticmethod
    def listForStudent(db, student_id, semester):
        sections = query(db, """
            SELECT s.section_id, s.course_id, c.title, c.credit_hours, s.capacity,
                   s.capacity - s.enrolled_count AS seats_left, i.name AS instructor
            FROM sections s
            JOIN courses c ON c.course_id = s.course_id
            LEFT JOIN instructors i ON i.instructor_id = s.instructor_id
            WHERE s.semester = %s
            ORDER BY s.course_id""", (semester,))
        for s in sections:
            s['times'] = query(db, """
                SELECT day, start_time, end_time FROM section_meetings
                WHERE section_id = %s""", (s['section_id'],))
            s['missing'] = Prerequisite.get_missing(student_id, s['course_id'])
            s['taken'] = Enrollment.alreadyTaken(db, student_id, s['course_id'])
        return sections

    @staticmethod
    def hasAvailableSeat(section):
        return section['enrolled_count'] < section['capacity']

    @staticmethod
    def incrementEnrolled(db, section_id):
        return execute(db, """
            UPDATE sections SET enrolled_count = enrolled_count + 1
            WHERE section_id = %s AND enrolled_count < capacity""", (section_id,)) == 1

    @staticmethod
    def decrementEnrolled(db, section_id):
        execute(db, """
            UPDATE sections SET enrolled_count = enrolled_count - 1
            WHERE section_id = %s AND enrolled_count > 0""", (section_id,))


class Enrollment:
    @staticmethod
    def registered(db, student_id, semester):
        return query(db, """
            SELECT s.section_id, s.course_id, c.title, c.credit_hours
            FROM enrollments e
            JOIN sections s ON s.section_id = e.section_id
            JOIN courses c ON c.course_id = s.course_id
            WHERE e.student_id = %s AND e.status = 'REGISTERED'
              AND s.semester = %s""", (student_id, semester))

    @staticmethod
    def alreadyTaken(db, student_id, course_id):
        # Registered now, or passed before
        return bool(query(db, """
            SELECT e.enrollment_id
            FROM enrollments e JOIN sections s ON s.section_id = e.section_id
            WHERE e.student_id = %s AND s.course_id = %s
              AND (e.status = 'REGISTERED'
                   OR (e.status = 'COMPLETED' AND e.grade <> 'F'))""",
            (student_id, course_id)))

    @staticmethod
    def register(db, student_id, section_id):
        execute(db, """
            INSERT INTO enrollments (student_id, section_id, status)
            VALUES (%s, %s, 'REGISTERED')""", (student_id, section_id))

    @staticmethod
    def drop(db, student_id, section_id):
        return execute(db, """
            UPDATE enrollments SET status = 'DROPPED'
            WHERE student_id = %s AND section_id = %s
              AND status = 'REGISTERED'""", (student_id, section_id)) > 0


class CreditHourCalculator:
    MIN_HOURS = 12
    MAX_HOURS = 18

    @staticmethod
    def calculateTotal(db, student_id, semester):
        courses = Enrollment.registered(db, student_id, semester)
        return sum(c['credit_hours'] for c in courses)

    @staticmethod
    def checkLimits(total):
        low, high = CreditHourCalculator.MIN_HOURS, CreditHourCalculator.MAX_HOURS
        if low <= total <= high:
            return ''
        return f'Warning: credit hours should be between {low} and {high}.'