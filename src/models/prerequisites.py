from DB import query_all
GRADES = ["A", "A-", "B+", "B", "B-", "C+", "C", "C-", "F"]



def meets_min_grade(grade, min_grade):
    if not min_grade:
        return grade is not None and grade != "F"
    if grade not in GRADES:
        return False
    return GRADES.index(grade) <= GRADES.index(min_grade)


class Prerequisite:
    @staticmethod
    def get_prerequisite_details(course_id):
        return query_all(
            "SELECT p.prereq_id, c.title AS prereq_name, p.min_grade "
            "FROM prerequisites p JOIN courses c ON c.course_id = p.prereq_id "
            "WHERE p.course_id = %s ORDER BY p.prereq_id", (course_id,))

    @staticmethod
    def check_prerequisites(student_id, course_id):
        prerequisites = Prerequisite.get_prerequisites(course_id)
        if not prerequisites:
            return True

        completed_courses = query_all(
            "SELECT s.course_id, e.grade FROM enrollments e "
            "JOIN sections s ON e.section_id = s.section_id "
            "WHERE e.student_id = %s AND e.status = 'COMPLETED'", (student_id,))
        completed_dict = {row['course_id']: row['grade'] for row in completed_courses}

        for prereq_course_id, min_grade in prerequisites:
            if prereq_course_id not in completed_dict or \
                    not min_grade(completed_dict[prereq_course_id], min_grade):
                return False
        return True

    @staticmethod
    def is_satisfied(student_id, course_id):
        return not Prerequisite.get_missing(student_id, course_id)