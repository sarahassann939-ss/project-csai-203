from models.registration_models import query

class Schedule:
    @staticmethod
    def hasConflict(db, student_id, section_id):
        new_meeting = query(db,"SELECT day, start_time, end_time FROM section_meetings WHERE section_id = %s", (section_id,))
        

        registered_meetings = query(db, """
            SELECT m.day, m.start_time, m.end_time
            FROM enrollments e
            JOIN sections s ON e.section_id = s.section_id
            JOIN section_meetings m ON s.section_id = m.section_id
            WHERE e.student_id = %s
              AND e.status = 'REGISTERED'
              AND s.semester = (SELECT semester FROM sections WHERE section_id = %s)
        """, (student_id, section_id))
        for new in new_meeting:
            for registered in registered_meetings:
                if new['day'] == registered['day']:
                    if (new['start_time'] < registered['end_time'] and new['end_time'] > registered['start_time']):
                        return True
        return False



    @staticmethod
    def getWeeklyTimetable(db, student_id, semester):
        schedule = query(db, """
            SELECT s.section_id, c.title, s.semester, m.day, m.start_time, m.end_time,m.location
            FROM enrollments e
            JOIN sections s ON e.section_id = s.section_id
            JOIN courses c ON s.course_id = c.course_id
            JOIN section_meetings m ON s.section_id = m.section_id
            WHERE e.student_id = %s
              AND e.status = 'REGISTERED'
              AND s.semester = %s
              ORDER BY FIELD(m.day, 'Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday'), m.start_time
        """, (student_id, semester))
        return schedule
       
    
       
  