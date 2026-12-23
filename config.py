
import os

from dotenv import load_dotenv


# Load local environment variables without overriding
# variables already provided by the hosting environment.
load_dotenv()


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL")

    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    # Session lifetime: 2 hours
    PERMANENT_SESSION_LIFETIME = 7200

    # CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600


# Check required environment variables
if not Config.SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is missing.")

if not Config.DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is missing.")
