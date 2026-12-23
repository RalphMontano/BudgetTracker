
from datetime import date
from decimal import Decimal, InvalidOperation

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
from flask_login import login_required, current_user

from extensions import db
from models.expense import Expense


expenses_bp = Blueprint(
    "expenses",
    __name__,
    url_prefix="/expenses"
)


CATEGORIES = [
    "Food",
    "Transportation",
    "Shopping",
    "Bills",
    "Entertainment",
    "Health",
    "Education",
    "Other"
]


def get_valid_amount(value):

    try:
        amount = Decimal(value)

        if not amount.is_finite():
            return None

        if amount <= 0 or amount > Decimal("99999999.99"):
            return None

        return amount.quantize(Decimal("0.01"))

    except (InvalidOperation, ValueError):
        return None


# Display the logged-in user's expenses
@expenses_bp.route("/")
@login_required
def index():

    expenses = Expense.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Expense.expense_date.desc(),
        Expense.id.desc()
    ).all()

    return render_template(
        "expenses/index.html",
        expenses=expenses
    )


# Add a new expense
@expenses_bp.route("/add", methods=["GET", "POST"])
@login_required
def add():

    if request.method == "POST":

        amount = get_valid_amount(
            request.form.get("amount", "").strip()
        )

        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        expense_date_value = request.form.get("expense_date", "").strip()

        if amount is None:
            flash("Please enter a valid expense amount.", "danger")
            return redirect(url_for("expenses.add"))

        if category not in CATEGORIES:
            flash("Please select a valid category.", "danger")
            return redirect(url_for("expenses.add"))

        if len(description) > 255:
            flash("Description must not exceed 255 characters.", "danger")
            return redirect(url_for("expenses.add"))

        try:
            expense_date = date.fromisoformat(expense_date_value)

        except ValueError:
            flash("Please enter a valid expense date.", "danger")
            return redirect(url_for("expenses.add"))

        new_expense = Expense(
            user_id=current_user.id,
            amount=amount,
            category=category,
            description=description,
            expense_date=expense_date
        )

        db.session.add(new_expense)
        db.session.commit()

        flash("Expense added successfully!", "success")

        return redirect(url_for("expenses.index"))

    return render_template(
        "expenses/add.html",
        categories=CATEGORIES,
        today=date.today().isoformat()
    )


# Edit an existing expense
@expenses_bp.route("/edit/<int:expense_id>", methods=["GET", "POST"])
@login_required
def edit(expense_id):

    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":

        amount = get_valid_amount(
            request.form.get("amount", "").strip()
        )

        category = request.form.get("category", "").strip()
        description = request.form.get("description", "").strip()
        expense_date_value = request.form.get("expense_date", "").strip()

        if amount is None:
            flash("Please enter a valid expense amount.", "danger")
            return redirect(url_for("expenses.edit", expense_id=expense.id))

        if category not in CATEGORIES:
            flash("Please select a valid category.", "danger")
            return redirect(url_for("expenses.edit", expense_id=expense.id))

        if len(description) > 255:
            flash("Description must not exceed 255 characters.", "danger")
            return redirect(url_for("expenses.edit", expense_id=expense.id))

        try:
            expense_date = date.fromisoformat(expense_date_value)

        except ValueError:
            flash("Please enter a valid expense date.", "danger")
            return redirect(url_for("expenses.edit", expense_id=expense.id))

        expense.amount = amount
        expense.category = category
        expense.description = description
        expense.expense_date = expense_date

        db.session.commit()

        flash("Expense updated successfully!", "success")

        return redirect(url_for("expenses.index"))

    return render_template(
        "expenses/edit.html",
        expense=expense,
        categories=CATEGORIES
    )


# Delete an expense
@expenses_bp.route("/delete/<int:expense_id>", methods=["POST"])
@login_required
def delete(expense_id):

    expense = Expense.query.filter_by(
        id=expense_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(expense)
    db.session.commit()

    flash("Expense deleted successfully.", "success")

    return redirect(url_for("expenses.index"))
