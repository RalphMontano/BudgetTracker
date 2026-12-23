
from datetime import date, timedelta
from decimal import Decimal

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func

from extensions import db
from models.expense import Expense


dashboard_bp = Blueprint(
    "dashboard",
    __name__,
    url_prefix="/dashboard"
)


@dashboard_bp.route("/")
@login_required
def index():

    today = date.today()

    # Monthly date range
    month_start = today.replace(day=1)

    if today.month == 12:
        next_month = date(today.year + 1, 1, 1)
    else:
        next_month = date(today.year, today.month + 1, 1)

    # Weekly date range: Monday to Sunday
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)

    # Default spending amount
    zero = Decimal("0.00")

    # Calculate monthly spending
    monthly_spent = db.session.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= month_start,
        Expense.expense_date < next_month
    ).scalar() or zero

    # Calculate weekly spending
    weekly_spent = db.session.query(
        func.coalesce(func.sum(Expense.amount), 0)
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= week_start,
        Expense.expense_date <= week_end
    ).scalar() or zero

    # Calculate remaining budgets
    monthly_budget = current_user.monthly_budget or zero
    weekly_budget = current_user.weekly_budget or zero

    monthly_remaining = monthly_budget - monthly_spent
    weekly_remaining = weekly_budget - weekly_spent

    # Calculate monthly progress percentages
    monthly_progress = 0
    weekly_progress = 0

    if monthly_budget > 0:
        monthly_progress = min(
            float(monthly_spent / monthly_budget * 100),
            100
        )

    if weekly_budget > 0:
        weekly_progress = min(
            float(weekly_spent / weekly_budget * 100),
            100
        )


    # Monthly category breakdown
    category_totals = db.session.query(
        Expense.category,
        func.sum(Expense.amount).label("total")
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= month_start,
        Expense.expense_date < next_month
    ).group_by(
        Expense.category
    ).order_by(
        func.sum(Expense.amount).desc()
    ).all()

    category_breakdown = []

    for category, total in category_totals:

        if monthly_spent > 0:
            percentage = float(total / monthly_spent * 100)
        else:
            percentage = 0

        category_breakdown.append(
            (category, total, percentage)
        )


    # Recent expenses
    recent_expenses = Expense.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Expense.expense_date.desc(),
        Expense.id.desc()
    ).limit(5).all()

    return render_template(
        "dashboard/dashboard.html",
        user=current_user,
        monthly_spent=monthly_spent,
        weekly_spent=weekly_spent,
        monthly_remaining=monthly_remaining,
        weekly_remaining=weekly_remaining,
        monthly_progress=monthly_progress,
        weekly_progress=weekly_progress,
        category_breakdown=category_breakdown,
        recent_expenses=recent_expenses
    )
