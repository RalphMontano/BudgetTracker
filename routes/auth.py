
import re

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from flask_login import login_user, logout_user, login_required

from extensions import db, limiter
from models.user import User


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# Check password requirements
def validate_password(password):

    if len(password) < 8 or len(password) > 10:
        return False

    if not re.search(r"[A-Z]", password):
        return False

    if not re.search(r"[a-z]", password):
        return False

    if not re.search(r"[0-9]", password):
        return False

    if not re.search(r"[^A-Za-z0-9\s]", password):
        return False

    return True


# User registration
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not email or not password or not confirm_password:
            flash("Please fill in all required fields.", "danger")
            return redirect(url_for("auth.register"))

        if len(username) > 50:
            flash("Username must not exceed 50 characters.", "danger")
            return redirect(url_for("auth.register"))

        if len(email) > 120:
            flash("Email must not exceed 120 characters.", "danger")
            return redirect(url_for("auth.register"))

        if not validate_password(password):
            flash(
                "Password must contain 8–10 characters, "
                "an uppercase letter, a lowercase letter, "
                "a number, and a special character.",
                "danger"
            )
            return redirect(url_for("auth.register"))

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return redirect(url_for("auth.register"))

        existing_user = User.query.filter(
            db.or_(
                User.username == username,
                User.email == email
            )
        ).first()

        if existing_user:
            flash("Username or email is already registered.", "danger")
            return redirect(url_for("auth.register"))

        new_user = User(
            username=username,
            email=email
        )

        new_user.set_password(password)

        db.session.add(new_user)
        db.session.commit()

        flash("Account created successfully! Please log in.", "success")

        return redirect(url_for("auth.login"))

    return render_template("auth/register.html")


# User login
@auth_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", methods=["POST"])
def login():
    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):

            login_user(user)

            # Apply the two-hour session lifetime
            session.permanent = True

            flash("Welcome back!", "success")

            return redirect(url_for("home"))

        flash("Invalid username or password.", "danger")

    return render_template("auth/login.html")


# User logout
@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("You have been logged out.", "success")

    return redirect(url_for("auth.login"))
