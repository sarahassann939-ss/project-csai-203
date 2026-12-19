from flask import Blueprint, render_template, request, abort
from models.course import Course
from models.prerequisites import Prerequisite
from auth_utils import login_required
from models.course_search import CourseSearch

course_blueprint = Blueprint('course', __name__)

@course_blueprint.route('/courses')
@login_required()
def list_courses():
    keyword = request.args.get('keyword', '')
    department = request.args.get('department', None)
    elective_param = request.args.get('elective')
    if elective_param == '1':
        is_elective = True
    elif elective_param == '0':
        is_elective = False
    else:
        is_elective = None
    results = CourseSearch.search_courses(keyword, department, is_elective)
    return render_template('course_list.html', courses=results, keyword=keyword, department=department, elective=bool(is_elective),departments=Course.get_department())

@course_blueprint.route('/courses/electives')
@login_required()
def electives():
    return render_template('course_list.html', courses=Course.get_electives(), keyword='', department=None, elective=True, departments=Course.get_department())

@course_blueprint.route('/courses/<course_id>')
@login_required()
def course_detail(course_id):
    course = Course.get_course_by_id(course_id)
    if not course:
        return render_template("error.html", message="Course not found"), 404
    prerequisites = Prerequisite.get_prerequisites(course_id)
    sections = Course.get_sections(course_id)
    return render_template('course_detail.html', course=course, prerequisites=prerequisites, sections=sections)   