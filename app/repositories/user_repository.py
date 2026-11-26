from app.extensions import db
from app.models import User


def add_user(user):
    """Stage a new user. The service commits it."""
    db.session.add(user)
    db.session.flush()
    return user


def get_user_by_id(user_id):
    """Return the user with this id, or None."""
    return db.session.get(User, user_id)


def get_user_by_email(email):
    """Return the user with this normalized email, or None."""
    return User.query.filter_by(email=email).first()
