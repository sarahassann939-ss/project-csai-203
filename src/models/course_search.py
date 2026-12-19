from DB import query_all
from models.course import Course

class CourseSearch:
    @staticmethod
    def search_courses(keyword, department=None, elective=None):
        sql_query = ("SELECT DISTINCT c.* FROM courses c "
                     "LEFT JOIN sections s ON s.course_id = c.course_id "
                     "LEFT JOIN instructors i ON i.instructor_id = s.instructor_id "
                     "WHERE (c.title LIKE %s OR c.course_id LIKE %s "
                     "OR c.department LIKE %s OR i.name LIKE %s)")
        params = [f"%{keyword}%"] * 4
        if department:
            sql_query += " AND c.department = %s"
            params.append(department)
        if elective:
            sql_query += " AND c.is_elective = %s"
            params.append(1 if elective else 0) 
        sql_query += " ORDER BY c.course_id"
        rows = query_all(sql_query, tuple(params))
        return [Course(row['course_id'], row['title'], row['description'],
                       row['department'], row['credit_hours'], row['is_elective'])
                for row in rows]        