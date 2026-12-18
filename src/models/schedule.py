from itertools import product

from models.prerequisites import Prerequisite
from models.registration_models import execute, query

class Schedule:
    MAX_COURSES = 6
    MAX_COMBINATIONS = 10000
    MAX_RESULTS = 10
    @staticmethod
    def hasConflict(db, student_id, section_id):
        new_meeting = query(db,"SELECT day, start_time, end_time FROM section_meetings WHERE section_id = %s", (section_id,))
        

        registered_meetings = query(db, """
            SELECT m.day, m.start_time, m.end_time
            FROM enrollments e
            JOIN sections s ON e.section_id = s.section_id
            JOIN section_meetings m ON s.section_id = m.section_id
            WHERE e.student_id = %s
              AND e.status = 'REGISTERED'
              AND s.semester = (SELECT semester FROM sections WHERE section_id = %s)
        """, (student_id, section_id))
        for new in new_meeting:
            for registered in registered_meetings:
                if new['day'] == registered['day']:
                    if (new['start_time'] < registered['end_time'] and new['end_time'] > registered['start_time']):
                        return True
        return False



    @staticmethod
    def getWeeklyTimetable(db, student_id, semester):
        schedule = query(db, """
            SELECT s.section_id, c.title, s.semester, m.day, m.start_time, m.end_time,m.location
            FROM enrollments e
            JOIN sections s ON e.section_id = s.section_id
            JOIN courses c ON s.course_id = c.course_id
            JOIN section_meetings m ON s.section_id = m.section_id
            WHERE e.student_id = %s
              AND e.status = 'REGISTERED'
              AND s.semester = %s
              ORDER BY FIELD(m.day, 'Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'), m.start_time
        """, (student_id, semester))
        return schedule
       


    @staticmethod
    def _sections_for_course(db, student_id, course_id, semester):
        """Return only sections with seats and satisfied prerequisites."""

        if Prerequisite.get_missing(student_id, course_id):
            return []

        sections = query(db, """
            SELECT section_id, course_id, capacity, enrolled_count
            FROM sections
            WHERE course_id = %s AND semester = %s
              AND enrolled_count < capacity
            ORDER BY section_id
        """, (course_id, semester))

        for section in sections:
            section['meetings'] = query(db, """
                SELECT day, start_time, end_time, location
                FROM section_meetings
                WHERE section_id = %s
                ORDER BY day, start_time
            """, (section['section_id'],))

        return sections

    @staticmethod
    def _registered_sections(db, student_id, semester):
        sections = query(db, """
            SELECT s.section_id, s.course_id
            FROM enrollments e
            JOIN sections s ON s.section_id = e.section_id
            WHERE e.student_id = %s AND e.status = 'REGISTERED'
              AND s.semester = %s
        """, (student_id, semester))

        for section in sections:
            section['meetings'] = query(db, """
                SELECT day, start_time, end_time
                FROM section_meetings WHERE section_id = %s
            """, (section['section_id'],))

        return sections

    @staticmethod
    def _sections_conflict(first, second):
        for one in first.get('meetings', []):
            for two in second.get('meetings', []):
                if (one['day'] == two['day'] and
                        one['start_time'] < two['end_time'] and
                        one['end_time'] > two['start_time']):
                    return True

        return False

    @staticmethod
    def generateTimetables(db, student_id, course_ids, semester, limit=10):
        """Generate conflict-free combinations for the selected courses."""

        course_ids = list(dict.fromkeys(course_ids))

        if not course_ids:
            raise ValueError('Choose at least one course.')

        if len(course_ids) > Schedule.MAX_COURSES:
            raise ValueError(
                f'Choose no more than {Schedule.MAX_COURSES} courses.'
            )

        registered = Schedule._registered_sections(
            db, student_id, semester
        )

        registered_courses = {
            section['course_id'] for section in registered
        }

        if registered_courses.intersection(course_ids):
            raise ValueError('A selected course is already registered.')

        options = []

        for course_id in course_ids:
            missing = Prerequisite.get_missing(student_id, course_id)

            if missing:
                raise ValueError(
                    'Missing prerequisites for ' + course_id +
                    ': ' + ', '.join(missing)
                )

            sections = Schedule._sections_for_course(
                db, student_id, course_id, semester
            )

            if not sections:
                return []

            options.append(sections)

        results = []
        checked = 0

        for combination in product(*options):
            checked += 1

            if checked > Schedule.MAX_COMBINATIONS:
                break

            conflict = False

            for index, section in enumerate(combination):
                if (
                    any(
                        Schedule._sections_conflict(section, previous)
                        for previous in combination[:index]
                    )
                    or
                    any(
                        Schedule._sections_conflict(section, fixed)
                        for fixed in registered
                    )
                ):
                    conflict = True
                    break

            if not conflict:
                results.append(list(combination))

                if len(results) >= min(limit, Schedule.MAX_RESULTS):
                    break

        return results

    @staticmethod
    def save(db, student_id, semester, section_ids):
        """Revalidate selected sections and save one generated schedule."""

        section_ids = list(dict.fromkeys(section_ids))

        if not section_ids:
            raise ValueError('Choose a timetable to save.')

        if len(section_ids) > Schedule.MAX_COURSES:
            raise ValueError('Too many sections in this timetable.')

        registered = Schedule._registered_sections(
            db, student_id, semester
        )

        registered_courses = {
            section['course_id'] for section in registered
        }

        selected = []

        for section_id in section_ids:
            rows = query(db, """
                SELECT section_id, course_id, capacity, enrolled_count
                FROM sections
                WHERE section_id = %s AND semester = %s
            """, (section_id, semester))

            if not rows:
                raise ValueError(
                    'One of the selected sections is no longer available.'
                )

            section = rows[0]

            if section['enrolled_count'] >= section['capacity']:
                raise ValueError('A selected section is full.')

            if section['course_id'] in registered_courses:
                raise ValueError('A selected course is already registered.')

            if Prerequisite.get_missing(student_id, section['course_id']):
                raise ValueError(
                    'A selected course has missing prerequisites.'
                )

            section['meetings'] = query(db, """
                SELECT day, start_time, end_time
                FROM section_meetings WHERE section_id = %s
            """, (section_id,))

            selected.append(section)

        if len({s['course_id'] for s in selected}) != len(selected):
            raise ValueError(
                'Choose only one section for each course.'
            )

        for index, section in enumerate(selected):
            if (
                any(
                    Schedule._sections_conflict(section, previous)
                    for previous in selected[:index]
                )
                or
                any(
                    Schedule._sections_conflict(section, fixed)
                    for fixed in registered
                )
            ):
                raise ValueError(
                    'The selected timetable has a time conflict.'
                )

        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO schedules (student_id, semester) VALUES (%s, %s)",
            (student_id, semester)
        )

        schedule_id = cursor.lastrowid
        cursor.close()

        for section_id in section_ids:
            execute(db, """
                INSERT INTO schedule_sections (schedule_id, section_id)
                VALUES (%s, %s)
            """, (schedule_id, section_id))

        return schedule_id

       
  