from flask import Blueprint, render_template, session, abort

from DB import get_db_connection
from controllers.auth_utils import login_required
from models.schedule import Schedule
from models.course import Course

SEMESTER = 'Fall 2026'
schedule_bp = Blueprint('schedule', __name__)


@schedule_bp.get('/schedule')
@login_required('student')
def view_timetable():
    db = get_db_connection()
    student_id = session['user_id']
    timetable = Schedule.getWeeklyTimetable(db, student_id, SEMESTER)
    db.close()
    return render_template('timetable.html', timetable=timetable)

@schedule_bp.get('/courses/<course_id>/sections')
@login_required()
def view_sections_schedule(course_id):
    course = Course.get_course_by_id(db, course_id)
    if not course:
        abort(404, description="Course not found")
    sections = Course.get_sections(db, course_id)
    
    return render_template('sections_schedule.html', course=course, sections=sections)
