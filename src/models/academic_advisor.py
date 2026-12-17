from DB import query_one

class AcademicAdvisor:
    @staticmethod
    def get_for_student(student_id):
        return query_one(
            "SELECT a.advisor_id, a.name, a.email "
            "FROM students s JOIN advisors a ON a.advisor_id = s.advisor_id "
            "WHERE s.student_id = %s", (student_id,))