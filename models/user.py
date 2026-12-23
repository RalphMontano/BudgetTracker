
from datetime import datetime
from decimal import Decimal

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

from extensions import db


class User(UserMixin, db.Model):

    __tablename__ = "users"

    # Account information
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    # Personal budgets
    monthly_budget = db.Column(
        db.Numeric(10, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    weekly_budget = db.Column(
        db.Numeric(10, 2),
        default=Decimal("0.00"),
        nullable=False
    )

    # Account creation date
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # Connect this account to its expenses
    expenses = db.relationship(
        "Expense",
        backref="owner",
        lazy=True
    )

    # Securely save the password as a hash
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    # Check whether the entered password is correct
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
