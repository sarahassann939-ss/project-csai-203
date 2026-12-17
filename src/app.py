from flask import Flask, render_template
from config import Config
from controllers.course_controller import course_blueprint
from controllers.registration_controller import registration_blueprint 
from controllers.registration_controller import registration_blueprint
from controllers.schedule_controller import schedule_bp
from controllers.auth_controller import auth_blueprint
from controllers.admin_controller import admin_bp



app = Flask(__name__, template_folder='templates')
app.config.from_object(Config)
    
app.register_blueprint(auth_blueprint)
app.register_blueprint(registration_blueprint)
app.register_blueprint(course_blueprint)
app.register_blueprint(registration_blueprint)
app.register_blueprint(schedule_bp)
app.register_blueprint(admin_bp)
@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', message="Page not found"), 404

if __name__ == '__main__':
    app.run(debug=True)
