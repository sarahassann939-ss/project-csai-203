from DB import query_all, query_one, execute_query
from models.course import Course
from models.prerequisites import GRADES

DAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday']


class CourseAdmin:

    @staticmethod
    def list_courses():
        rows = query_all("SELECT * FROM courses ORDER BY course_id")
        courses = []

        for row in rows:
            courses.append(Course(
                row['course_id'],
                row['title'],
                row['description'],
                row['department'],
                row['credit_hours'],
                row['is_elective']
            ))

        return courses

    @staticmethod
    def get_course(course_id):
        row = query_one(
            "SELECT * FROM courses WHERE course_id = %s",
            (course_id,)
        )

        if row:
            return Course(
                row['course_id'],
                row['title'],
                row['description'],
                row['department'],
                row['credit_hours'],
                row['is_elective']
            )

        return None

    @staticmethod
    def add_course(course_id, title, description, department, credit_hours, is_elective):
        course_id = (course_id or '').strip()
        title = (title or '').strip()
        department = (department or '').strip()

        if not course_id or not title or not department:
            raise ValueError('Code, title and department are required.')

        if not str(credit_hours).isdigit() or int(credit_hours) <= 0:
            raise ValueError('Credit hours must be a positive number.')

        if CourseAdmin.get_course(course_id):
            raise ValueError('A course with this code already exists.')

        execute_query(
            "INSERT INTO courses VALUES (%s, %s, %s, %s, %s, %s)",
            (course_id, title, description, department, int(credit_hours), is_elective)
        )

    @staticmethod
    def update_course(course_id, title, description, department, credit_hours, is_elective):
        title = (title or '').strip()
        department = (department or '').strip()

        if not CourseAdmin.get_course(course_id):
            raise ValueError('Course not found.')

        if not title or not department:
            raise ValueError('Title and department are required.')

        if not str(credit_hours).isdigit() or int(credit_hours) <= 0:
            raise ValueError('Credit hours must be a positive number.')

        execute_query(
            "UPDATE courses SET title=%s, description=%s, department=%s, "
            "credit_hours=%s, is_elective=%s WHERE course_id=%s",
            (title, description, department, int(credit_hours), is_elective, course_id)
        )

    @staticmethod
    def delete_course(course_id):
        if not CourseAdmin.get_course(course_id):
            raise ValueError('Course not found.')

        row = query_one(
            "SELECT COUNT(*) AS n FROM enrollments e "
            "JOIN sections s ON e.section_id = s.section_id "
            "WHERE s.course_id = %s "
            "AND e.status IN ('REGISTERED', 'COMPLETED')",
            (course_id,)
        )

        if row['n'] > 0:
            raise ValueError('Cannot delete: students are registered in or completed this course.')

        # if another course needs this one as a prerequisite, do not delete it
        needed_by = query_all(
            "SELECT course_id FROM prerequisites WHERE prereq_id = %s",
            (course_id,)
        )

        if needed_by:
            raise ValueError('Cannot delete: it is a prerequisite of ' + needed_by[0]['course_id'] + '.')

        execute_query(
            "DELETE FROM courses WHERE course_id = %s",
            (course_id,)
        )

    @staticmethod
    def get_prerequisites(course_id):
        return query_all(
            "SELECT p.prereq_id, p.min_grade, c.title "
            "FROM prerequisites p "
            "JOIN courses c ON c.course_id = p.prereq_id "
            "WHERE p.course_id = %s",
            (course_id,)
        )

    @staticmethod
    def add_prerequisite(course_id, prereq_id, min_grade):
        if not CourseAdmin.get_course(course_id):
            raise ValueError('Course not found.')

        if not CourseAdmin.get_course(prereq_id):
            raise ValueError('The prerequisite course does not exist.')

        if course_id == prereq_id:
            raise ValueError('A course cannot be its own prerequisite.')

        if min_grade not in GRADES:
            raise ValueError('Invalid minimum grade.')

        row = query_one(
            "SELECT 1 FROM prerequisites "
            "WHERE course_id = %s AND prereq_id = %s",
            (course_id, prereq_id)
        )

        if row:
            raise ValueError('This prerequisite already exists.')

        # A needs B and B needs A would be a loop
        loop = query_one(
            "SELECT 1 FROM prerequisites "
            "WHERE course_id = %s AND prereq_id = %s",
            (prereq_id, course_id)
        )

        if loop:
            raise ValueError('This course is already a prerequisite of ' + prereq_id + '.')

        execute_query(
            "INSERT INTO prerequisites VALUES (%s, %s, %s)",
            (course_id, prereq_id, min_grade)
        )

    @staticmethod
    def remove_prerequisite(course_id, prereq_id):
        execute_query(
            "DELETE FROM prerequisites WHERE course_id = %s AND prereq_id = %s",
            (course_id, prereq_id)
        )


class SectionAdmin:

    @staticmethod
    def instructors():
        return query_all(
            "SELECT instructor_id, name FROM instructors ORDER BY name"
        )

    @staticmethod
    def get_section(section_id, course_id):
        # the section must belong to this course
        return query_one(
            "SELECT * FROM sections WHERE section_id = %s AND course_id = %s",
            (section_id, course_id)
        )

    @staticmethod
    def list_for_course(course_id):
        sections = query_all(
            "SELECT s.*, i.name AS instructor_name "
            "FROM sections s "
            "LEFT JOIN instructors i ON i.instructor_id = s.instructor_id "
            "WHERE s.course_id = %s ORDER BY s.section_id",
            (course_id,)
        )

        for section in sections:
            section['meetings'] = query_all(
                "SELECT * FROM section_meetings "
                "WHERE section_id = %s ORDER BY day, start_time",
                (section['section_id'],)
            )

        return sections

    @staticmethod
    def check_instructor(instructor_id):
        if instructor_id in ('', 'none', None):
            return None

        if not str(instructor_id).isdigit():
            raise ValueError('Invalid instructor.')

        row = query_one(
            "SELECT 1 FROM instructors WHERE instructor_id = %s",
            (int(instructor_id),)
        )

        if not row:
            raise ValueError('Instructor not found.')

        return int(instructor_id)

    @staticmethod
    def add_section(course_id, instructor_id, capacity, semester):
        semester = (semester or '').strip()

        if not CourseAdmin.get_course(course_id):
            raise ValueError('Course not found.')

        if not semester:
            raise ValueError('Semester is required.')

        if not str(capacity).isdigit() or int(capacity) <= 0:
            raise ValueError('Capacity must be a positive number.')

        instructor_id = SectionAdmin.check_instructor(instructor_id)

        execute_query(
            "INSERT INTO sections "
            "(course_id, instructor_id, capacity, enrolled_count, semester) "
            "VALUES (%s, %s, %s, 0, %s)",
            (course_id, instructor_id, int(capacity), semester)
        )

    @staticmethod
    def update_section(course_id, section_id, instructor_id, capacity):
        section = SectionAdmin.get_section(section_id, course_id)

        if not section:
            raise ValueError('Section not found.')

        if not str(capacity).isdigit() or int(capacity) <= 0:
            raise ValueError('Capacity must be a positive number.')

        if int(capacity) < section['enrolled_count']:
            raise ValueError('Capacity cannot be less than enrolled students.')

        instructor_id = SectionAdmin.check_instructor(instructor_id)

        execute_query(
            "UPDATE sections SET instructor_id = %s, capacity = %s "
            "WHERE section_id = %s",
            (instructor_id, int(capacity), section_id)
        )

    @staticmethod
    def delete_section(course_id, section_id):
        section = SectionAdmin.get_section(section_id, course_id)

        if not section:
            raise ValueError('Section not found.')

        row = query_one(
            "SELECT COUNT(*) AS n FROM enrollments "
            "WHERE section_id = %s AND status IN ('REGISTERED', 'COMPLETED')",
            (section_id,)
        )

        if section['enrolled_count'] > 0 or row['n'] > 0:
            raise ValueError('Cannot delete a section that has registered or completed students.')

        execute_query(
            "DELETE FROM sections WHERE section_id = %s",
            (section_id,)
        )


class SectionMeeting:

    @staticmethod
    def add_meeting(course_id, section_id, day, start_time, end_time, location):
        if not SectionAdmin.get_section(section_id, course_id):
            raise ValueError('Section not found.')

        if day not in DAYS:
            raise ValueError('Invalid day.')

        if not start_time or not end_time:
            raise ValueError('Enter valid start and end times.')

        if end_time <= start_time:
            raise ValueError('End time must be after start time.')

        overlap = query_one(
            "SELECT 1 FROM section_meetings "
            "WHERE section_id = %s AND day = %s "
            "AND start_time < %s AND end_time > %s",
            (section_id, day, end_time, start_time)
        )

        if overlap:
            raise ValueError('This overlaps another meeting of the same section.')
        execute_query(
            "INSERT INTO section_meetings "
            "(section_id, day, start_time, end_time, location) "
            "VALUES (%s, %s, %s, %s, %s)",
            (section_id, day, start_time, end_time, location)
        )

    @staticmethod
    def delete_meeting(course_id, meeting_id):
        row = query_one(
            "SELECT 1 FROM section_meetings m "
            "JOIN sections s ON s.section_id = m.section_id "
            "WHERE m.meeting_id = %s AND s.course_id = %s",
            (meeting_id, course_id)
        )

        if not row:
            raise ValueError('Meeting not found.')
        execute_query(
            "DELETE FROM section_meetings WHERE meeting_id = %s",
            (meeting_id,)
        )
