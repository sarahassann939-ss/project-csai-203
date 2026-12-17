"""Transcript model: grade points, semester GPA, cumulative GPA (FR7, FR8, FR15).

This file is part of the MODEL layer. It knows about grades, credit hours and
the database, but nothing about HTML or HTTP.
"""
from DB import query_all

# ASSUMPTION - confirm with the university before the demo.
# Our system only uses these 9 grades (same list as models/prerequisites.py).
# Points are the common 4.0 scale. If the official scale is different,
# change the numbers here and nowhere else.
GRADE_POINTS = {
    'A': 4.0, 'A-': 3.7,
    'B+': 3.3, 'B': 3.0, 'B-': 2.7,
    'C+': 2.3, 'C': 2.0, 'C-': 1.7,
    'F': 0.0,
}
PASSING_GRADES = [g for g in GRADE_POINTS if g != 'F']

# Used to sort semesters in time order ("Fall 2025" < "Spring 2026" < "Fall 2026").
TERM_ORDER = {'Spring': 1, 'Summer': 2, 'Fall': 3}


def semester_sort_key(semester):
    """'Fall 2026' -> (2026, 3). Sorting by this key gives chronological order."""
    term, _, year = semester.partition(' ')
    try:
        year = int(year)
    except ValueError:
        year = 0
    return (year, TERM_ORDER.get(term, 0))


def calculate_gpa(courses):
    """GPA = sum(points x credit hours) / sum(credit hours).

    `courses` is a list of dicts with 'grade' and 'credit_hours'.
    Returns None when there are no graded credit hours (avoids dividing by zero).
    A grade of F counts as 0.0 points, so it lowers the GPA.
    """
    total_points = 0.0
    total_credits = 0
    for course in courses:
        points = GRADE_POINTS.get(course['grade'])
        if points is None:          # unknown grade: ignore it
            continue
        total_points += points * course['credit_hours']
        total_credits += course['credit_hours']
    if total_credits == 0:
        return None
    return round(total_points / total_credits, 2)


def latest_attempts(courses):
    """Retake rule used for the cumulative GPA.

    ASSUMPTION - confirm with the university: when a student takes the same
    course more than once, only the MOST RECENT attempt counts in the cGPA.
    Older attempts still appear on the transcript and in their own semester GPA.
    """
    best = {}
    for course in courses:
        rank = (semester_sort_key(course['semester']), course.get('enrollment_id', 0))
        current = best.get(course['course_id'])
        if current is None or rank > current[0]:
            best[course['course_id']] = (rank, course)
    return [pair[1] for pair in best.values()]


class Transcript:
    """The academic record of ONE student (identified by student_id)."""

    def __init__(self, student_id):
        self.student_id = student_id
        self._courses = None            # filled the first time we need it

    def getCompletedCourses(self):
        """All graded, completed courses of the student, oldest semester first."""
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
        """Semesters in which the student has graded courses, oldest first."""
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
        """FR7: GPA of one semester."""
        return calculate_gpa(self.getSemesterCourses(semester))

    def calculateCGPA(self):
        """FR8: cumulative GPA over all semesters, using the retake rule."""
        return calculate_gpa(latest_attempts(self.getCompletedCourses()))

    def getTotalHours(self):
        """Credit hours earned: passed courses, each course counted once."""
        return sum(c['credit_hours'] for c in latest_attempts(self.getCompletedCourses())
                   if c['grade'] != 'F')

    def getBlocks(self):
        """Everything the transcript page needs, one block per semester."""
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
