from flask import Blueprint, render_template, request, redirect, url_for, flash, abort

from DB import get_db_connection
from auth_utils import login_required
from models.admin import CourseAdmin, SectionAdmin, SectionMeeting, DAYS
from models.notification import Notification
from models.prerequisites import GRADES
from models.registration_models import Enrollment, Section

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

SEMESTER = 'Fall 2026'


def handle_action(action, message):
    try:
        action()
        flash(message, 'success')
    except ValueError as e:
        flash(str(e), 'danger')


def back(course_id):
    return redirect(url_for('admin.manage_course', course_id=course_id))


@admin_bp.get('/courses')
@login_required('admin')
def list_courses():
    courses = CourseAdmin.list_courses()
    return render_template('admin_courses.html', courses=courses, selected=None)


@admin_bp.post('/courses/add')
@login_required('admin')
def add_course():
    f = request.form

    handle_action(
        lambda: CourseAdmin.add_course(
            f.get('course_id'),
            f.get('title'),
            f.get('description'),
            f.get('department'),
            f.get('credit_hours'),
            f.get('is_elective') == '1'
        ),
        'Course added.'
    )

    return redirect(url_for('admin.list_courses'))


@admin_bp.get('/courses/<course_id>')
@login_required('admin')
def manage_course(course_id):
    course = CourseAdmin.get_course(course_id)

    if not course:
        abort(404)

    return render_template(
        'admin_courses.html',
        selected=course,
        prerequisites=CourseAdmin.get_prerequisites(course_id),
        other_courses=[c for c in CourseAdmin.list_courses()
                       if c.course_id != course_id],
        sections=SectionAdmin.list_for_course(course_id),
        instructors=SectionAdmin.instructors(),
        days=DAYS,
        grades=GRADES,
        semester=SEMESTER
    )


@admin_bp.post('/courses/<course_id>/update')
@login_required('admin')
def update_course(course_id):
    f = request.form

    handle_action(
        lambda: CourseAdmin.update_course(
            course_id,
            f.get('title'),
            f.get('description'),
            f.get('department'),
            f.get('credit_hours'),
            f.get('is_elective') == '1'
        ),
        'Course updated.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/delete')
@login_required('admin')
def delete_course(course_id):
    try:
        CourseAdmin.delete_course(course_id)
        flash('Course deleted.', 'success')
        return redirect(url_for('admin.list_courses'))
    except ValueError as e:
        flash(str(e), 'danger')
    return back(course_id)


@admin_bp.post('/courses/<course_id>/prerequisites/add')
@login_required('admin')
def add_prerequisite(course_id):
    f = request.form

    handle_action(
        lambda: CourseAdmin.add_prerequisite(
            course_id, f.get('prereq_id'), f.get('min_grade')
        ),
        'Prerequisite added.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/prerequisites/<prereq_id>/remove')
@login_required('admin')
def remove_prerequisite(course_id, prereq_id):
    handle_action(
        lambda: CourseAdmin.remove_prerequisite(course_id, prereq_id),
        'Prerequisite removed.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/sections/add')
@login_required('admin')
def add_section(course_id):
    f = request.form

    handle_action(
        lambda: SectionAdmin.add_section(
            course_id,
            f.get('instructor_id'),
            f.get('capacity'),
            f.get('semester')
        ),
        'Section created.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/sections/<int:section_id>/update')
@login_required('admin')
def update_section(course_id, section_id):
    f = request.form

    handle_action(
        lambda: SectionAdmin.update_section(
            course_id,
            section_id,
            f.get('instructor_id'),
            f.get('capacity')
        ),
        'Section updated.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/sections/<int:section_id>/delete')
@login_required('admin')
def delete_section(course_id, section_id):
    handle_action(
        lambda: SectionAdmin.delete_section(course_id, section_id),
        'Section deleted.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/sections/<int:section_id>/meetings/add')
@login_required('admin')
def add_meeting(course_id, section_id):
    f = request.form

    handle_action(
        lambda: SectionMeeting.add_meeting(
            course_id,
            section_id,
            f.get('day'),
            f.get('start_time'),
            f.get('end_time'),
            f.get('location')
        ),
        'Meeting added.'
    )

    return back(course_id)


@admin_bp.post('/courses/<course_id>/meetings/<int:meeting_id>/delete')
@login_required('admin')
def delete_meeting(course_id, meeting_id):
    handle_action(
        lambda: SectionMeeting.delete_meeting(course_id, meeting_id),
        'Meeting removed.'
    )

    return back(course_id)


@admin_bp.get('/grades')
@login_required('admin')
def grade_entry():
    """Admin picks a section and sees its students with a grade box each."""
    db = get_db_connection()
    try:
        sections = Section.listAll(db)
        selected = None
        students = []
        section_id = request.args.get('section_id', type=int)
        if section_id:
            selected = next((s for s in sections if s['section_id'] == section_id), None)
            if selected is None:
                abort(404)
            students = Enrollment.listForSection(db, section_id)
    finally:
        db.close()
    return render_template('admin_grades.html', sections=sections, selected=selected,
                           students=students, grades=GRADES)


@admin_bp.post('/grades/<int:enrollment_id>')
@login_required('admin')
def save_grade(enrollment_id):
    """Save one grade and notify the student in the SAME transaction (FR20)."""
    db = get_db_connection()
    try:
        row = Enrollment.setGrade(db, enrollment_id, request.form.get('grade'))
        if row['changed']:
            was_graded = row['status'] == 'COMPLETED'
            Notification.create(
                db, row['student_id'], row['course_id'],
                Notification.gradeMessage(row['course_id'], row['title'],
                                          request.form.get('grade'), was_graded))
            db.commit()
            flash('Grade saved. The student was notified.', 'success')
        else:
            flash('This grade was already saved. No notification was sent.', 'warning')
    except ValueError as e:
        db.rollback()
        flash(str(e), 'danger')
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
    section_id = request.form.get('section_id', type=int)
    if section_id:
        return redirect(url_for('admin.grade_entry', section_id=section_id))
    return redirect(url_for('admin.grade_entry'))
