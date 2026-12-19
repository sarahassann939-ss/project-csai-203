from flask import Flask, render_template, jsonify
from config import Config
from template_filters import register_filters
from controllers.course_controller import course_blueprint
from controllers.registration_controller import registration_blueprint
from controllers.schedule_controller import schedule_bp
from controllers.auth_controller import auth_blueprint
from controllers.admin_controller import admin_bp
from controllers.student_services_controller import services_blueprint
from controllers.grade_controller import grade_blueprint
from controllers.notification_controller import notification_blueprint
from controllers.attendance_controller import attendance_bp




app = Flask(__name__, template_folder='templates')
app.config.from_object(Config)
register_filters(app)
app.register_blueprint(auth_blueprint)
app.register_blueprint(registration_blueprint)
app.register_blueprint(course_blueprint)
app.register_blueprint(services_blueprint)
app.register_blueprint(admin_bp)
app.register_blueprint(schedule_bp)
app.register_blueprint(grade_blueprint)
app.register_blueprint(notification_blueprint)
app.register_blueprint(attendance_bp)
@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', message="You do not have permission to access this resource"), 403
@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', message="Page not found"), 404
@app.errorhandler(500)
def internal_server_error(e):
    return render_template('error.html', message="Something went wrong. Please try again"), 500

if __name__ == '__main__':
    app.run(debug=Config.DEBUG)

@app.route("/health")
def health():
    return {"status": "ok"}, 200
