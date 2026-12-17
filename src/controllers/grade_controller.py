from flask import Blueprint, render_template, request, session, abort

from controllers.auth_utils import login_required
from models.transcript import Transcript

grade_blueprint = Blueprint('grades', __name__)


@grade_blueprint.get('/grades')
@login_required('student')
def view_grades():
    """FR7 + FR8: semester GPA (with a semester selector) and cGPA."""
    transcript = Transcript(session['user_id'])      # always the logged-in student
    semesters = transcript.getSemesters()
    selected = request.args.get('semester') or (semesters[-1] if semesters else None)
    if selected is not None and selected not in semesters:
        abort(404)
    return render_template(
        'grades.html',
        semesters=semesters,
        selected=selected,
        courses=transcript.getSemesterCourses(selected) if selected else [],
        semester_gpa=transcript.calculateSemesterGPA(selected) if selected else None,
        cgpa=transcript.calculateCGPA())


@grade_blueprint.get('/transcript')
@login_required('student')
def view_transcript():
    """FR15: the full transcript of the logged-in student (never of someone else)."""
    transcript = Transcript(session['user_id'])
    return render_template(
        'transcript.html',
        blocks=transcript.getBlocks(),
        cgpa=transcript.calculateCGPA(),
        total_hours=transcript.getTotalHours())
