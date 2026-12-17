from flask import Blueprint, render_template, redirect, url_for, session, abort

from DB import get_db_connection
from controllers.auth_utils import login_required
from models.notification import Notification

notification_blueprint = Blueprint('notifications', __name__)


@notification_blueprint.app_context_processor
def inject_unread_count():
    """Makes `unread_count` available in EVERY template (the badge in the navbar)."""
    if session.get('user_role') != 'student':
        return {}
    try:
        db = get_db_connection()
        try:
            return {'unread_count': Notification.unreadCount(db, session['user_id'])}
        finally:
            db.close()
    except Exception:
        # A problem with the badge must never break the page the user asked for.
        return {'unread_count': 0}


@notification_blueprint.get('/notifications')
@login_required('student')
def view_notifications():
    db = get_db_connection()
    try:
        items = Notification.listForStudent(db, session['user_id'])
    finally:
        db.close()
    return render_template('notifications.html', notifications=items)


@notification_blueprint.post('/notifications/<int:notification_id>/read')
@login_required('student')
def mark_read(notification_id):
    db = get_db_connection()
    try:
        found = Notification.markRead(db, notification_id, session['user_id'])
        db.commit()
    finally:
        db.close()
    if not found:
        abort(404)          # not yours or does not exist: do not reveal which
    return redirect(url_for('notifications.view_notifications'))
