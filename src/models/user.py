from werkzeug.security import check_password_hash
from DB import query_one


class User:
    def __init__(self, user_id, name, email, password_hash, role):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password = password_hash
        self.role = role

    @classmethod
    def _from_row(cls, row):
        if row is None:
            return None
        return cls(row['user_id'], row['name'], row['email'], row['password_hash'], row['role'])

    @classmethod
    def get_user_by_email(cls, email):
        row = query_one("SELECT * FROM users WHERE email = %s", (email,))
        return cls._from_row(row)

    @classmethod
    def get_user_by_id(cls, user_id):
        row = query_one("SELECT * FROM users WHERE user_id = %s", (user_id,))
        return cls._from_row(row)

    def verify_password(self, password):
        return check_password_hash(self.password, password)

    def is_admin(self):
        return self.role == 'admin'

    @staticmethod
    def authenticate(email, password):
        user = User.get_user_by_email(email)
        if user and user.verify_password(password):
            return user
        return None