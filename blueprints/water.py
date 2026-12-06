from datetime import date

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from blueprints.access import current_user_id, require_login
from blueprints.entry_actions import (
    delete_entry_and_flash,
    entry_form_values,
    load_entry_for_edit,
    repository,
    save_entry_form,
)
from features import DEFAULT_WATER_GOAL_OZ
from summaries import (
    daily_totals,
    goal_percent,
    total_for_date,
    window_start,
)
from validation import validate_goal


water_bp = Blueprint("water", __name__)
water_bp.before_request(require_login)

RANGE_DAYS = {
    "1w": 7,
    "1m": 30,
}
RANGE_LABELS = {
    "1w": "1W",
    "1m": "1M",
}
DEFAULT_RANGE = "1w"


@water_bp.route(
    "/water",
    methods=["GET", "POST"],
)
def page():
    errors = []
    status = 200

    if request.method == "POST":
        form = request.form.to_dict()
        errors = save_entry_form("water", form)

        if not errors:
            return redirect(url_for("water.page"))

        status = 400
    else:
        form = {"date": date.today().isoformat()}
        edit_id = request.args.get("edit")

        if edit_id:
            entry = load_entry_for_edit("water", edit_id)

            if entry is None:
                errors = ["Entry not found."]
                status = 404
            else:
                form = entry_form_values(entry)

    range_key = request.args.get("range", DEFAULT_RANGE)

    if range_key not in RANGE_DAYS:
        range_key = DEFAULT_RANGE

    days = RANGE_DAYS[range_key]
    today = date.today()

    window_entries = repository().list_entries_in_range(
        "water",
        current_user_id(),
        window_start(days, today),
        today.isoformat(),
    )

    goal_oz = (
        repository().get_water_goal(current_user_id())
        or DEFAULT_WATER_GOAL_OZ
    )
    today_total = total_for_date(window_entries, today.isoformat())
    percent = goal_percent(today_total, goal_oz)

    entries = repository().list_entries(
        "water",
        current_user_id(),
    )

    return render_template(
        "water.html",
        form=form,
        errors=errors,
        editing=bool(form.get("entry_id")),
        entries=entries,
        today_total=today_total,
        goal_oz=goal_oz,
        percent=percent,
        bar_percent=min(percent, 100),
        chart=daily_totals(window_entries, today, days),
        range_key=range_key,
        range_labels=RANGE_LABELS,
        range_days=days,
    ), status


@water_bp.post("/water/entries/<entry_id>/delete")
def delete(entry_id: str):
    delete_entry_and_flash("water", entry_id)

    return redirect(url_for("water.page"))


@water_bp.post("/water/goal")
def goal():
    goal_oz, errors = validate_goal(request.form.to_dict())

    for error in errors:
        flash(error, "error")

    if not errors:
        try:
            repository().set_water_goal(current_user_id(), goal_oz)
        except ValueError as exc:
            flash(str(exc), "error")
        else:
            flash("Daily goal updated.", "success")

    return redirect(url_for("water.page"))
