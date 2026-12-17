from flask import Blueprint, render_template, redirect, url_for, session, flash

from DB import get_db_connection
from controllers.auth_utils import login_required
from models.prerequisites import Prerequisite
from models.registration_models import Section, Enrollment, CreditHourCalculator
from models.schedule import Schedule

SEMESTER = 'Fall 2026'
registration_blueprint = Blueprint('registration', __name__)


@registration_blueprint.get('/registration')
@login_required('student')
def view_registration():
    db = get_db_connection()
    student_id = session['user_id']
    total = CreditHourCalculator.calculateTotal(db, student_id, SEMESTER)
    page = render_template(
        'registration.html',
        sections=Section.listForStudent(db, student_id, SEMESTER),
        registered=Enrollment.registered(db, student_id, SEMESTER),
        total=total,
        warning=CreditHourCalculator.checkLimits(total))
    db.close()
    return page


@registration_blueprint.post('/registration/add/<int:section_id>')
@login_required('student')
def register_course(section_id):
    db = get_db_connection()
    student_id = session['user_id']
    section = Section.find(db, section_id, SEMESTER)

    if not section:
        flash('Section not found.', 'danger')
    elif Enrollment.alreadyTaken(db, student_id, section['course_id']):
        flash('You already registered or passed this course.', 'danger')
    elif not Prerequisite.is_satisfied(student_id, section['course_id']):
        missing = Prerequisite.get_missing(student_id, section['course_id'])
        flash('Missing prerequisites: ' + ', '.join(missing), 'danger')
    elif not Section.hasAvailableSeat(section):
        flash('This section is full.', 'danger')
    elif Schedule.hasConflict(db, student_id, section_id):
        flash('Time conflict with another course.', 'danger')
    elif not Section.incrementEnrolled(db, section_id):
        flash('This section is full.', 'danger')
    else:
        Enrollment.register(db, student_id, section_id)
        db.commit()
        flash('Course registered.', 'success')

    db.close()
    return redirect(url_for('registration.view_registration'))


@registration_blueprint.post('/registration/remove/<int:section_id>')
@login_required('student')
def remove_course(section_id):
    db = get_db_connection()
    if Enrollment.drop(db, session['user_id'], section_id):
        Section.decrementEnrolled(db, section_id)
        db.commit()
        flash('Course removed.', 'success')
    else:
        flash('You are not registered in this section.', 'danger')
    db.close()
    return redirect(url_for('registration.view_registration'))