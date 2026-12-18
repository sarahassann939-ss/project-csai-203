from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort

from DB import get_db_connection
from auth_utils import login_required
from models.attendance import Attendance
from models.registration_models import Section

attendance_bp = Blueprint('attendance', __name__)


@attendance_bp.get('/admin/attendance')
@login_required('admin')
def admin_attendance():
    db = get_db_connection()
    try:
        sections = Section.listAll(db)
        section_id = request.args.get('section_id', type=int)
        selected = None
        students = []
        if section_id:
            selected = next((s for s in sections if s['section_id'] == section_id), None)
            if selected is None:
                abort(404)
            students = Attendance.getSectionStudents(db, section_id)
    finally:
        db.close()
    return render_template('admin_attendance.html', sections=sections,
                           selected=selected, students=students)


@attendance_bp.post('/admin/attendance')
@login_required('admin')
def save_attendance():
    section_id = request.form.get('section_id', type=int)
    attendance_date = request.form.get('date')
    db = get_db_connection()
    try:
        if not section_id:
            raise ValueError('Choose a section first.')
        students = Attendance.getSectionStudents(db, section_id)
        if not students:
            raise ValueError('Choose a section with registered students.')
        for student in students:
            status = request.form.get(f"status_{student['student_id']}")
            Attendance.record(db, student['student_id'], section_id,
                              attendance_date, status)
        db.commit()
        flash('Attendance saved successfully.', 'success')
    except ValueError as e:
        db.rollback()
        flash(str(e), 'danger')
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    return redirect(url_for('attendance.admin_attendance', section_id=section_id))


@attendance_bp.get('/attendance')
@login_required('student')
def student_attendance():
    db = get_db_connection()
    try:
        records = Attendance.getStudentRecords(db, session['user_id'])
        summary = Attendance.getAttendanceSummary(records)
    finally:
        db.close()
    return render_template('attendance.html', records=records, summary=summary)