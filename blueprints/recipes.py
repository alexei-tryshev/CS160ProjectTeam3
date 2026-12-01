from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from blueprints.access import current_user_id, require_login
from blueprints.entry_actions import repository, save_entry_form
from meal_plan import daily_targets, remaining
from recipes import DIETS, MEAL_TYPES, clean_options, meal_budget, recommend_recipes
from summaries import calories_total, macros_total

recipes_bp = Blueprint("recipes", __name__)
recipes_bp.before_request(require_login)


def _left_today(plan):
    """What is left of today's targets, or None without a meal plan."""
    if not plan:
        return None
    today = date.today().isoformat()
    entries = repository().list_entries_in_range("nutrition", current_user_id(), today, today)
    eaten = dict(macros_total(entries, today, today))
    eaten["calories"] = calories_total(entries, today, today)
    return remaining(daily_targets(plan), eaten)


@recipes_bp.route("/recipes", methods=["GET", "POST"])
def page():
    plan = session.get("meal_plan")
    goal = plan["goal"] if plan else ""
    budget = meal_budget(_left_today(plan))
    options = clean_options(request.form if request.method == "POST" else {})
    searched = request.method == "POST"
    recipes = recommend_recipes(budget, options, goal) if searched else []

    return render_template(
        "recipes.html",
        plan=plan,
        budget=budget,
        options=options,
        diets=DIETS,
        meal_types=MEAL_TYPES,
        recipes=recipes,
        searched=searched,
    )


@recipes_bp.post("/recipes/log")
def log_recipe():
    """Save a recommended recipe as today's nutrition entry."""
    form = {
        key: request.form.get(key, "")
        for key in ("food", "calories", "protein_g", "carbs_g", "fat_g")
    }
    form["date"] = date.today().isoformat()
    errors = save_entry_form("nutrition", form)
    if errors:
        for error in errors:
            flash(error, "error")
        return redirect(url_for("recipes.page"))
    return redirect(url_for("meal_plan.page") if session.get("meal_plan") else url_for("nutrition.page"))