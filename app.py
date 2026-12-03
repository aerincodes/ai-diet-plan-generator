import logging
import os
import secrets

from flask import (Flask, abort, flash, jsonify, redirect, render_template,
                   request, session, url_for)

from config import Config
from modules.ai_engine import AIError, ai_available, generate_diet_plan
from modules.local_engine import build_local_plan
from modules.nutrition import daily_targets
from modules.parser import PlanParseError, parse_diet_response
from modules.prompt_builder import build_prompt
from modules.storage import PlanStore
from modules.validator import (VALID_ACTIVITIES, VALID_DIETS, VALID_GENDERS,
                               VALID_GOALS, sanitise, validate_user_input)

app = Flask(__name__)
app.config.from_object(Config)
store = PlanStore(os.path.join(app.instance_path, "diet_plans.db"))
log = logging.getLogger("diet_planner")

FORM_FIELDS = {
    "name": "name", "age": "age", "gender": "gender", "weight_kg": "weight",
    "height_cm": "height", "activity": "activity_level", "goal": "health_goal",
    "diet_type": "diet_type", "allergies": "allergies",
}


@app.context_processor
def inject_choices():
    return {
        "GENDERS": VALID_GENDERS, "ACTIVITIES": VALID_ACTIVITIES,
        "GOALS": VALID_GOALS, "DIETS": VALID_DIETS,
        "ai_enabled": ai_available(app.config),
    }


def _owner() -> str:
    """Random per-browser token so users only see their own saved plans."""
    session.permanent = True
    if "owner" not in session:
        session["owner"] = secrets.token_urlsafe(24)
    return session["owner"]


def create_plan(user: dict, seed=None):
    """Return (plan, targets, source, notice). Falls back to the built-in engine."""
    targets = daily_targets(user)
    notice = None

    if ai_available(app.config):
        try:
            raw = generate_diet_plan(build_prompt(user, targets), app.config)
            return parse_diet_response(raw), targets, "ai", None
        except (AIError, PlanParseError) as exc:
            log.warning("AI generation failed: %s", exc)
            notice = (f"{exc} We used the built-in nutrition engine instead, "
                      "so your plan is still ready.")

    plan = parse_diet_response(build_local_plan(user, targets, seed))
    return plan, targets, "builtin", notice


# ── Pages ──────────────────────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html", form_data=session.get("last_user"))


@app.route("/generate", methods=["POST"])
def generate():
    raw = {key: request.form.get(field, "") for key, field in FORM_FIELDS.items()}
    user = sanitise(raw)
    errors = validate_user_input(user)
    if errors:
        return render_template("index.html", errors=errors, form_data=user), 400
    return _generate_and_redirect(user)


@app.route("/regenerate", methods=["POST"])
def regenerate():
    """FR-14: new plan from the saved details, without re-entering the form."""
    user = session.get("last_user")
    if not user or validate_user_input(user):
        flash("Please fill in your details first.")
        return redirect(url_for("index"))
    return _generate_and_redirect(user)


def _generate_and_redirect(user):
    try:
        plan, targets, source, notice = create_plan(user, seed=secrets.randbits(32))
    except Exception:  # noqa: BLE001 - never crash the user's request (NFR-08)
        log.exception("Plan generation failed")
        return render_template(
            "error.html",
            message="Sorry, we couldn't create your diet plan right now. Please try again in a minute.",
        ), 500

    session["last_user"] = user
    plan_id = store.save(_owner(), user, targets, plan, source, keep=app.config["HISTORY_LIMIT"])
    if notice:
        flash(notice)
    return redirect(url_for("results", plan_id=plan_id))


@app.route("/plan/<int:plan_id>", methods=["GET"])
def results(plan_id):
    record = store.get(_owner(), plan_id)
    if not record:
        abort(404)
    return render_template("results.html", record=record, user=record["user"],
                           targets=record["targets"], plan=record["plan"])


@app.route("/history", methods=["GET"])
def history():
    return render_template("history.html", records=store.list(_owner()))


# ── JSON API ───────────────────────────────────────────────────────────

@app.route("/api/plan", methods=["POST"])
def api_plan():
    """REST endpoint: POST JSON with the same fields as the form."""
    payload = request.get_json(silent=True) or {}
    user = sanitise({key: str(payload.get(key, "")) for key in FORM_FIELDS})
    errors = validate_user_input(user)
    if errors:
        return jsonify({"ok": False, "errors": errors}), 400
    try:
        plan, targets, source, notice = create_plan(user)
    except Exception:  # noqa: BLE001
        log.exception("API plan generation failed")
        return jsonify({"ok": False, "errors": ["Plan generation failed."]}), 500
    return jsonify({"ok": True, "source": source, "notice": notice,
                    "targets": targets, "plan": plan})


# ── Errors ─────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", message="We couldn't find that page or plan."), 404


@app.errorhandler(500)
def server_error(_):
    return render_template("error.html", message="Something went wrong on our side. Please try again."), 500


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1",
            port=int(os.environ.get("PORT", "5000")))
