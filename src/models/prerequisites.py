from DB import query_all
Grades = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "F"]

def meet_min_grade(grade, min_grade):
    if not min_grade:
        return grade is not None and grade != "F"
    if grade not in Grades or min_grade not in Grades:
        return False
    return list(Grades).index(grade) <= list(Grades).index(min_grade)

class Prerequisite:
    @staticmethod
    def get_prerequisites(course_id):
        rows = query_all(
            "SELECT prereq_id, min_grade FROM prerequisites WHERE course_id = %s",
            (course_id,))
        return [(row['prereq_id'], row['min_grade']) for row in rows]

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
            if prereq_course_id not in completed_dict or not meet_min_grade(completed_dict[prereq_course_id], min_grade):
                return False  
        return True  
    @staticmethod
    def is_satisfied(student_id, course_id):
        return Prerequisite.check_prerequisites(student_id, course_id)

    
