from DB import query_all, query_one

class Course:
    def __init__(self, course_id, title, description, department, credit_hours, is_elective):
        self.course_id = course_id
        self.title = title
        self.description = description
        self.department = department
        self.credit_hours = credit_hours
        self.is_elective = is_elective

    @classmethod
    def _from_row(cls, row):
        return cls(row['course_id'], row['title'], row['description'], row['department'], row['credit_hours'], row['is_elective'])
    @staticmethod
    def get_course_by_id(course_id):
        row = query_one("SELECT * FROM courses WHERE course_id = %s", (course_id,))
        if row is None:
            return None
        return Course(row['course_id'], row['title'], row['description'], row['department'], row['credit_hours'], row['is_elective'])
    @staticmethod
    def get_electives():
        rows = query_all("SELECT * FROM courses WHERE is_elective = TRUE")
        return [Course(row['course_id'], row['title'], row['description'], row['department'], row['credit_hours'], row['is_elective']) for row in rows]

    @staticmethod
    def get_department():
        rows = query_all("SELECT DISTINCT department FROM courses")
        return [row['department'] for row in rows]
    
    @staticmethod
    def get_sections(course_id):
        """Sections of a course with instructor name and seats left (FR18, FR9 display)."""
        sections = query_all(
            "SELECT s.section_id, s.semester, s.capacity, s.enrolled_count, "
            "       (s.capacity - s.enrolled_count) AS seats_left, "
            "       i.name AS instructor_name "
            "FROM sections s "
            "LEFT JOIN instructors i ON i.instructor_id = s.instructor_id "
            "WHERE s.course_id = %s ORDER BY s.section_id", (course_id,))
        for sec in sections:
            sec["meetings"] = query_all(
                "SELECT day, start_time, end_time, location "
                "FROM section_meetings WHERE section_id = %s ORDER BY day, start_time",
                (sec["section_id"],))
        return sections