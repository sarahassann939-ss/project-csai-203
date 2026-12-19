from flask import Blueprint, render_template, request, redirect, url_for, session
from models.user import User
from auth_utils import login_required


auth_blueprint = Blueprint('auth', __name__)

@auth_blueprint.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('auth.dashboard'))
    return redirect(url_for('auth.login'))

@auth_blueprint.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '')
        password = request.form.get('password', '')
        user = User.authenticate(email, password)
        if user:
            session.clear()
            session['user_id'] = user.user_id
            session['name'] = user.name
            session['user_role'] = user.role
            return redirect(url_for('auth.dashboard'))
        else:
            return render_template('login.html', error="Invalid email or password"), 401
    return render_template('login.html')

@auth_blueprint.route('/dashboard')
@login_required()
def dashboard():
    user = User.get_user_by_id(session['user_id'])
    if not user:
        return render_template("error.html", message="User not found"), 404
    return render_template('dashboard.html', user=user)


@auth_blueprint.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('auth.login'))