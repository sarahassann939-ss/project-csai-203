from DB import query_all
GRADES = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "F"]



def meets_min_grade(grade, min_grade):
    if grade not in GRADES:
        return False
    return GRADES.index(grade) >= GRADES.index(min_grade or 'D-')


class Prerequisite:
    @staticmethod
    def get_prerequisites(course_id):
        rows = query_all(
            "SELECT prereq_id, min_grade FROM prerequisites WHERE course_id = %s",
            (course_id,))
        return [(row['prereq_id'], row['min_grade']) for row in rows]

    @staticmethod
    def get_missing(student_id, course_id):
        completed = query_all(
            "SELECT s.course_id, e.grade FROM enrollments e "
            "JOIN sections s ON e.section_id = s.section_id "
            "WHERE e.student_id = %s AND e.status = 'COMPLETED'", (student_id,))
        return [
            prereq_id
            for prereq_id, min_grade in Prerequisite.get_prerequisites(course_id)
            if not any(row['course_id'] == prereq_id
                       and meets_min_grade(row['grade'], min_grade)
                       for row in completed)
        ]

    @staticmethod
    def is_satisfied(student_id, course_id):
        return not Prerequisite.get_missing(student_id, course_id)