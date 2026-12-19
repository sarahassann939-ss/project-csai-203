from flask import Blueprint, render_template, session
from models.academic_advisor import AcademicAdvisor
from models.instructor import Instructor
from auth_utils import login_required

services_blueprint = Blueprint('services',__name__)

@services_blueprint.route('/advisor')
@login_required(role="student")
def advisor():
    advisor_info = AcademicAdvisor.get_for_student(session['user_id'])
    return render_template('advisor.html', advisor=advisor_info)
@services_blueprint.route('/office-hours')
@login_required(role="student")
def office_hours():
    return render_template('office_hours.html', instructors=Instructor.get_all())