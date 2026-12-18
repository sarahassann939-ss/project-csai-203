from flask import Blueprint, flash, redirect, render_template, request, session, abort, url_for

from DB import get_db_connection, query_all
from auth_utils import login_required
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

@schedule_bp.get('/schedule/generator')
@login_required('student')
def schedule_generator():
    courses = query_all(
        "SELECT course_id, title FROM courses ORDER BY course_id"
    )

    return render_template(
        'generator.html',
        courses=courses,
        timetables=[],
        selected=[]
    )


@schedule_bp.post('/schedule/generator')
@login_required('student')
def generate_schedules():
    selected = request.form.getlist('course_ids')

    db = get_db_connection()

    try:
        timetables = Schedule.generateTimetables(
            db,
            session['user_id'],
            selected,
            SEMESTER
        )

    except ValueError as e:
        flash(str(e), 'danger')
        timetables = []

    finally:
        db.close()

    courses = query_all(
        "SELECT course_id, title FROM courses ORDER BY course_id"
    )

    if selected and not timetables:
        flash(
            'No possible timetable was found for these courses.',
            'danger'
        )

    return render_template(
        'generator.html',
        courses=courses,
        timetables=timetables,
        selected=selected
    )


@schedule_bp.post('/schedule/save')
@login_required('student')
def save_schedule():
    section_ids = request.form.getlist(
        'section_ids',
        type=int
    )

    db = get_db_connection()

    try:
        Schedule.save(
            db,
            session['user_id'],
            SEMESTER,
            section_ids
        )

        db.commit()

        flash(
            'Timetable saved successfully.',
            'success'
        )

    except ValueError as e:
        db.rollback()
        flash(str(e), 'danger')

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    return redirect(
        url_for('schedule.schedule_generator')
    )

@schedule_bp.get('/courses/<course_id>/sections')
@login_required()
def view_sections_schedule(course_id):
    course = Course.get_course_by_id(course_id)
    if not course:
        abort(404, description="Course not found")
    sections = Course.get_sections(course_id)

    return render_template('section_schedule.html', course=course, sections=sections)
