import os

from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


# Database manager
db = SQLAlchemy()


# User login manager
login_manager = LoginManager()

login_manager.login_view = "auth.login"
login_manager.login_message = "Please log in to continue."
login_manager.login_message_category = "warning"
login_manager.session_protection = "strong"


# CSRF protection
csrf = CSRFProtect()


# Login attempt protection
# Uses memory storage locally by default.
# A shared storage service can be configured for production.
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[],
    storage_uri=os.getenv(
        "RATELIMIT_STORAGE_URI",
        "memory://"
    )
)


# Load the logged-in user from the database
@login_manager.user_loader
def load_user(user_id):
    from models.user import User

    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None
