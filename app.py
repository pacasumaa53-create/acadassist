"""AcadAssist - Student Academic Performance Intervention System.

Flask entry point for the application.

System component: User Interface (web routes and JSON API) and application
wiring. Route functions are kept thin: they validate input, call the rule
engine, save to the assessment history, and return a response.

Run locally on Windows with:
    python app.py
"""

from functools import wraps

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException

from config import Config
from database.db import (
    clear_all,
    delete_assessment,
    get_assessment,
    init_db,
    list_assessments,
    save_assessment,
)
from engine.validator import validate_input

# The rule engine modules are imported separately so that the pages and the
# history API still work while any of these modules is still a placeholder.
try:
    from engine.knowledge_base import RULES
except ImportError:
    RULES = None

try:
    from engine.inference import evaluate
except ImportError:
    evaluate = None

try:
    from engine.explanation import build_explanation
except ImportError:
    build_explanation = None

app = Flask(__name__)
app.config.from_object(Config)

# Create the assessment history table as soon as the application starts.
init_db()


def _api_error(message, status):
    """Return a JSON error response with the given HTTP status code."""
    return jsonify({"error": message}), status


def _is_api_request():
    """Return True when the current request is under /api."""
    return request.path == "/api" or request.path.startswith("/api/")


def api_errors(view):
    """Decorator that turns unexpected API view errors into JSON 500 replies."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        try:
            return view(*args, **kwargs)
        except HTTPException as error:
            return _api_error(error.description or "Request failed.", error.code or 500)
        except Exception:
            app.logger.exception("Unhandled error in API view %s", view.__name__)
            return _api_error("Internal server error.", 500)

    return wrapped


# ---------------------------------------------------------------------------
# Error handlers (JSON for /api routes, normal HTML pages otherwise)
# ---------------------------------------------------------------------------


@app.errorhandler(404)
def handle_not_found(error):
    """Return JSON for missing API routes and the normal 404 page otherwise."""
    if _is_api_request():
        return _api_error("API endpoint not found.", 404)
    return error.get_response()


@app.errorhandler(405)
def handle_method_not_allowed(error):
    """Return JSON when an API route is called with the wrong HTTP method."""
    if _is_api_request():
        return _api_error("Method not allowed for this API endpoint.", 405)
    return error.get_response()


@app.errorhandler(500)
def handle_server_error(error):
    """Return JSON 500 errors for /api routes."""
    if _is_api_request():
        return _api_error("Internal server error.", 500)
    return error.get_response()


# ---------------------------------------------------------------------------
# Pages (render templates)
# ---------------------------------------------------------------------------


@app.route("/")
def index():
    """Assessment form page."""
    return render_template("index.html")


@app.route("/rules")
def rules_page():
    """Knowledge base viewer page."""
    return render_template("rules.html")


@app.route("/history")
def history_page():
    """Assessment history page."""
    return render_template("history.html")


@app.route("/about")
def about():
    """About page with project description, members, and how it works."""
    return render_template("about.html")


# ---------------------------------------------------------------------------
# JSON API
# ---------------------------------------------------------------------------


@app.route("/api/assess", methods=["POST"])
@api_errors
def api_assess():
    """Validate facts, evaluate rules, explain, save, and return the result."""
    raw = request.get_json(silent=True)
    if raw is None:
        return jsonify({"errors": ["Request body must be valid JSON."]}), 400

    clean_facts, errors = validate_input(raw)
    if errors:
        return jsonify({"errors": errors}), 400

    if evaluate is None or build_explanation is None:
        return _api_error("The rule engine is not available yet.", 500)

    result = evaluate(clean_facts)
    explanation = build_explanation(result)
    assessment_id = save_assessment(clean_facts, result, explanation)

    return jsonify(
        {
            "assessment_id": assessment_id,
            "facts": clean_facts,
            "result": result,
            "explanation": explanation,
        }
    )


@app.route("/api/rules")
@api_errors
def api_rules():
    """Return all rules from the knowledge base."""
    if RULES is None:
        return _api_error("The knowledge base is not available yet.", 500)
    return jsonify(RULES)


@app.route("/api/history")
@api_errors
def api_history_list():
    """Return assessment summaries, newest first."""
    return jsonify(list_assessments())


@app.route("/api/history/<int:assessment_id>")
@api_errors
def api_history_detail(assessment_id):
    """Return one full assessment, or 404 if it does not exist."""
    record = get_assessment(assessment_id)
    if record is None:
        return _api_error("Assessment not found.", 404)
    return jsonify(record)


@app.route("/api/history/<int:assessment_id>", methods=["DELETE"])
@api_errors
def api_history_delete(assessment_id):
    """Delete one assessment, or return 404 if it does not exist."""
    deleted = delete_assessment(assessment_id)
    if not deleted:
        return _api_error("Assessment not found.", 404)
    return jsonify({"deleted": True, "assessment_id": assessment_id})


@app.route("/api/history", methods=["DELETE"])
@api_errors
def api_history_clear():
    """Delete all assessments."""
    removed = clear_all()
    return jsonify({"deleted_count": removed})


if __name__ == "__main__":
    # Debug mode is enabled only when the app is run directly with python app.py.
    app.run(host=Config.HOST, port=Config.PORT, debug=True)
