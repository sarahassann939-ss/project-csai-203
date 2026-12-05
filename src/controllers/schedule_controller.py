from flask import Blueprint, render_template, session

from DB import get_db_connection
from controllers.auth_utils import login_required
from models.schedule import Schedule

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
