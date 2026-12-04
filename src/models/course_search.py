from DB import query_all
from course import Course

class CourseSearch:
    @staticmethod
    def search_courses(keyword, department=None, elective=None):
        """Search for courses by keyword in name or description."""
        sql_query = "SELECT * FROM courses WHERE (name LIKE %s OR description LIKE %s)"
        params = [f"%{keyword}%", f"%{keyword}%"]
        if department:
            sql_query += " AND department = %s"
            params.append(department)
        if elective is not None:
            sql_query += " AND is_elective = %s"
            params.append(elective)
        sql_query += " ORDER BY course_id"
        rows = query_all(sql_query, tuple(params))
        return [Course(row['id'], row['name'], row['description'], row['credits']) for row in rows]