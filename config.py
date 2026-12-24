import os

from dotenv import load_dotenv


# Load environment variables from .env.
load_dotenv(override=False)


# Detect the application environment.
APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
IS_PRODUCTION = APP_ENV == "production"


# Select the correct database.
if IS_PRODUCTION:
    DATABASE_URL = os.getenv("TIDB_DATABASE_URL")
else:
    DATABASE_URL = os.getenv("DATABASE_URL")


# Ensure SQLAlchemy uses PyMySQL.
if DATABASE_URL and DATABASE_URL.startswith("mysql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "mysql://",
        "mysql+pymysql://",
        1
    )


class Config:

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = DATABASE_URL
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        IS_PRODUCTION
        or os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    PERMANENT_SESSION_LIFETIME = 7200

    # CSRF protection
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = 3600


# Validate required settings.
if not Config.SECRET_KEY:
    raise ValueError("SECRET_KEY environment variable is missing.")

if len(Config.SECRET_KEY) < 32:
    raise ValueError("SECRET_KEY must contain at least 32 characters.")

if not Config.SQLALCHEMY_DATABASE_URI:
    raise ValueError(
        f"Database URL is missing for {APP_ENV} environment."
    )

if not Config.SQLALCHEMY_DATABASE_URI.startswith("mysql+pymysql://"):
    raise ValueError("Database URL must use the PyMySQL driver.")
