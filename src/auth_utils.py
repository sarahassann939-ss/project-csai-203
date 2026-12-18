from functools import wraps
from flask import session, redirect, url_for, abort

def login_required(role=None):
    """Use as @login_required, @login_required(), @login_required('admin') or @login_required('student')."""
    if callable(role):
        view = role
        @wraps(view)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('auth.login'))
            return view(*args, **kwargs)
        return decorated_function
    def decorator(view):
        @wraps(view)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return redirect(url_for('auth.login'))
            if role and session.get('user_role') != role:
                abort(403)  
            return view(*args, **kwargs)
        return decorated_function
    return decorator