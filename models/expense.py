
from datetime import datetime

from extensions import db


class Expense(db.Model):

    __tablename__ = "expenses"

    # Database constraints
    __table_args__ = (
        db.CheckConstraint(
            "amount > 0",
            name="check_expense_amount_positive"
        ),
    )

    # Expense information
    id = db.Column(
        db.Integer,
        primary_key=True
    )

    # Link each expense to its owner
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    # Amount spent
    amount = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    # Expense category
    category = db.Column(
        db.String(50),
        nullable=False
    )

    # Optional description
    description = db.Column(
        db.String(255),
        nullable=True
    )

    # Date the expense happened
    expense_date = db.Column(
        db.Date,
        nullable=False
    )

    # Date the expense was recorded
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
