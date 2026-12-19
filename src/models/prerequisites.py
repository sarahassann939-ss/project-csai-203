from DB import query_all
GRADES = ["A", "A-", "B+", "B", "B-", "C+", "C", "C-","D+","D","D-", "F"]


def meets_min_grade(grade, min_grade):
    if not min_grade:
        return grade is not None and grade != "F"
    if grade not in GRADES or min_grade not in GRADES:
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
    def get_prerequisites(course_id):
        return Prerequisite.get_prerequisite_details(course_id)

    @staticmethod
    def get_missing(student_id, course_id):
        prerequisites = Prerequisite.get_prerequisite_details(course_id)
        if not prerequisites:
            return []
        completed = query_all(
            "SELECT s.course_id, e.grade FROM enrollments e "
            "JOIN sections s ON e.section_id = s.section_id "
            "WHERE e.student_id = %s AND e.status = 'COMPLETED'", (student_id,))
        best = {}
        for row in completed:
            grade = row['grade']
            if grade not in GRADES:
                continue
            old = best.get(row['course_id'])
            if old is None or GRADES.index(grade) < GRADES.index(old):
                best[row['course_id']] = grade
        return [p['prereq_id'] for p in prerequisites
                if not meets_min_grade(best.get(p['prereq_id']), p['min_grade'])]

    @staticmethod
    def check_prerequisites(student_id, course_id):
        return not Prerequisite.get_missing(student_id, course_id)

    @staticmethod
    def is_satisfied(student_id, course_id):
        return not Prerequisite.get_missing(student_id, course_id)