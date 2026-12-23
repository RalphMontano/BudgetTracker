
from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from extensions import db


budgets_bp = Blueprint(
    "budgets",
    __name__,
    url_prefix="/budgets"
)


@budgets_bp.route("/", methods=["GET", "POST"])
@login_required
def settings():

    if request.method == "POST":

        monthly_value = request.form.get("monthly_budget", "").strip()
        weekly_value = request.form.get("weekly_budget", "").strip()

        try:
            monthly_budget = Decimal(monthly_value)
            weekly_budget = Decimal(weekly_value)

            if not monthly_budget.is_finite() or not weekly_budget.is_finite():
                raise InvalidOperation

            if monthly_budget < 0 or weekly_budget < 0:
                flash("Budgets cannot be negative.", "danger")
                return redirect(url_for("budgets.settings"))

            if monthly_budget > Decimal("99999999.99") or weekly_budget > Decimal("99999999.99"):
                flash("Please enter a smaller budget amount.", "danger")
                return redirect(url_for("budgets.settings"))

        except (InvalidOperation, ValueError):
            flash("Please enter valid budget amounts.", "danger")
            return redirect(url_for("budgets.settings"))

        current_user.monthly_budget = monthly_budget
        current_user.weekly_budget = weekly_budget

        db.session.commit()

        flash("Your budgets have been updated successfully!", "success")
        return redirect(url_for("dashboard.index"))

    return render_template(
        "budgets/settings.html",
        user=current_user
    )
