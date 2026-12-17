from DB import query_all

class Instructor:
    @staticmethod
    def get_all():
        return query_all(
            "SELECT instructor_id, name, email, office_hours, office_location "
            "FROM instructors ORDER BY name") 
