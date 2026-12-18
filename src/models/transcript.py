from DB import query_all

GRADE_POINTS = {
    'A': 4.0, 'A-': 3.7,
    'B+': 3.3, 'B': 3.0, 'B-': 2.7,
    'C+': 2.3, 'C': 2.0, 'C-': 1.7,
    'F': 0.0,
}
PASSING_GRADES = [g for g in GRADE_POINTS if g != 'F']

TERM_ORDER = {'Spring': 1, 'Summer': 2, 'Fall': 3}


def semester_sort_key(semester):
    term, _, year = semester.partition(' ')
    try:
        year = int(year)
    except ValueError:
        year = 0
    return (year, TERM_ORDER.get(term, 0))


def calculate_gpa(courses):
    total_points = 0.0
    total_credits = 0
    for course in courses:
        points = GRADE_POINTS.get(course['grade'])
        if points is None:
            continue
        total_points += points * course['credit_hours']
        total_credits += course['credit_hours']
    if total_credits == 0:
        return None
    return round(total_points / total_credits, 2)


def latest_attempts(courses):
    best = {}
    for course in courses:
        rank = (semester_sort_key(course['semester']), course.get('enrollment_id', 0))
        current = best.get(course['course_id'])
        if current is None or rank > current[0]:
            best[course['course_id']] = (rank, course)
    return [pair[1] for pair in best.values()]


class Transcript:
    def __init__(self, student_id):
        self.student_id = student_id
        self._courses = None

    def getCompletedCourses(self):
        if self._courses is None:
            rows = query_all("""
                SELECT e.enrollment_id, s.course_id, c.title, c.credit_hours,
                       s.semester, e.grade
                FROM enrollments e
                JOIN sections s ON s.section_id = e.section_id
                JOIN courses c ON c.course_id = s.course_id
                WHERE e.student_id = %s
                  AND e.status = 'COMPLETED'
                  AND e.grade IS NOT NULL""", (self.student_id,))
            self._courses = sorted(
                rows, key=lambda r: (semester_sort_key(r['semester']), r['course_id']))
        return self._courses

    def getSemesters(self):
        seen = []
        for course in self.getCompletedCourses():
            if course['semester'] not in seen:
                seen.append(course['semester'])
        return seen

    def getSemesterCourses(self, semester):
        courses = [dict(c) for c in self.getCompletedCourses()
                   if c['semester'] == semester]
        for course in courses:
            course['points'] = GRADE_POINTS.get(course['grade'])
        return courses

    def calculateSemesterGPA(self, semester):
        return calculate_gpa(self.getSemesterCourses(semester))

    def calculateCGPA(self):
        return calculate_gpa(latest_attempts(self.getCompletedCourses()))

    def getTotalHours(self):
        return sum(c['credit_hours'] for c in latest_attempts(self.getCompletedCourses())
                   if c['grade'] != 'F')

    def getBlocks(self):
        counted = {c['enrollment_id'] for c in latest_attempts(self.getCompletedCourses())}
        blocks = []
        for semester in self.getSemesters():
            courses = self.getSemesterCourses(semester)
            for course in courses:
                course['retaken'] = course['enrollment_id'] not in counted
            blocks.append({
                'semester': semester,
                'courses': courses,
                'gpa': self.calculateSemesterGPA(semester),
                'hours': sum(c['credit_hours'] for c in courses),
            })
        return blocks
