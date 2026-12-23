from flask import Flask, redirect, url_for, render_template
from flask_login import current_user

from config import Config
from extensions import db, login_manager, csrf, limiter


# Create Flask application
app = Flask(__name__)

# Load settings
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
login_manager.init_app(app)
csrf.init_app(app)
limiter.init_app(app)


# Import models
from models.user import User
from models.expense import Expense

# Import routes
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.budgets import budgets_bp
from routes.expenses import expenses_bp


# Register routes
app.register_blueprint(auth_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(budgets_bp)
app.register_blueprint(expenses_bp)


# Create database tables
with app.app_context():
    db.create_all()

# Too many requests error
@app.errorhandler(429)
def too_many_requests(error):

    return render_template("429.html"), 429

# Page not found error
@app.errorhandler(404)
def page_not_found(error):

    return render_template("404.html"), 404

# Access forbidden error
@app.errorhandler(403)
def access_forbidden(error):

    return render_template("403.html"), 403

# Internal server error
@app.errorhandler(500)
def internal_server_error(error):

    db.session.rollback()

    return render_template("500.html"), 500

# Temporary 500 test route
@app.route("/test-500")
def test_500():

    from flask import abort

    abort(500)

# Homepage
@app.route("/")
def home():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    return redirect(url_for("auth.login"))


if __name__ == "__main__":
    app.run(debug=True)
