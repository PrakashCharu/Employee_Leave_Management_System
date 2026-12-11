from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    jsonify
)
from .services.api_service import api_request

client_bp = Blueprint("client", __name__)

@client_bp.route("/")
def home():
    if session.get("access_token"):
        return redirect(url_for("client.dashboard"))

    return redirect(url_for("client.login"))


@client_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return render_template("login.html")

    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not email or not password:
        flash("Please enter your email and password.", "error")
        return redirect(url_for("client.login"))

    response = api_request(
        "POST",
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
    )

    if response is None:
        flash("Backend API is unavailable. Please try again.", "error")
        return redirect(url_for("client.login"))

    if response.status_code != 200:
        message = response.json().get(
            "message",
            "Invalid email or password."
        )
        flash(message, "error")
        return redirect(url_for("client.login"))

    result = response.json()

    session.clear()
    session["access_token"] = result["access_token"]
    session["user"] = result["user"]

    flash("Login successful.", "success")

    return redirect(url_for("client.dashboard"))


@client_bp.route("/dashboard")
def dashboard():

    if not session.get("access_token"):
        return redirect(url_for("client.login"))

    filters = {}

    if request.args.get("status"):
        filters["status"] = request.args.get("status")

    if request.args.get("employee_id"):
        filters["employee_id"] = request.args.get("employee_id")

    response = api_request(
        "GET",
        "/leaves",
        params=filters
    )

    if response is None:
        flash("Unable to connect to the backend API.", "error")
        leaves = []
    elif response.status_code == 200:
        leaves = response.json().get("leaves", [])
    else:
        session.clear()
        flash("Your session is invalid. Please log in again.", "error")
        return redirect(url_for("client.login"))

    user = session.get("user", {})

    return render_template(
    "dashboard.html",
    leaves=leaves,
    user=user,
    selected_status=request.args.get("status", ""),
    selected_employee_id=request.args.get("employee_id", "")
)


@client_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash("You have been logged out.", "success")

    return redirect(url_for("client.login"))


# -------------------- Client API proxy routes --------------------

@client_bp.route("/client-api/leaves", methods=["POST"])
def client_create_leave():

    if not session.get("access_token"):
        return jsonify({
            "status": "error",
            "message": "Please log in first."
        }), 401

    user = session.get("user", {})

    if user.get("role") != "Employee":
        return jsonify({
            "status": "error",
            "message": "Only employees can create leave requests."
        }), 403

    data = request.get_json(silent=True)

    response = api_request(
        "POST",
        "/leaves",
        json=data
    )

    if response is None:
        return jsonify({
            "status": "error",
            "message": "Backend API is unavailable."
        }), 503

    return jsonify(response.json()), response.status_code


@client_bp.route(
    "/client-api/leaves/<int:leave_id>/decision",
    methods=["PATCH"]
)
def client_decide_leave(leave_id):

    if not session.get("access_token"):
        return jsonify({
            "status": "error",
            "message": "Please log in first."
        }), 401

    user = session.get("user", {})

    if user.get("role") != "Admin":
        return jsonify({
            "status": "error",
            "message": "Only administrators can decide leave requests."
        }), 403

    data = request.get_json(silent=True)

    response = api_request(
        "PATCH",
        f"/leaves/{leave_id}/decision",
        json=data
    )

    if response is None:
        return jsonify({
            "status": "error",
            "message": "Backend API is unavailable."
        }), 503

    return jsonify(response.json()), response.status_code


@client_bp.route("/client-api/leaves/<int:leave_id>", methods=["PUT"])
def client_update_leave(leave_id):
    if not session.get("access_token"):
        return jsonify({
            "status": "error",
            "message": "Please log in first."
        }), 401

    user = session.get("user", {})

    if user.get("role") != "Employee":
        return jsonify({
            "status": "error",
            "message": "Only employees can edit leave requests."
        }), 403

    data = request.get_json(silent=True) or {}

    response = api_request(
        "PUT",
        f"/leaves/{leave_id}",
        json=data
    )

    if response is None:
        return jsonify({
            "status": "error",
            "message": "Backend API is unavailable."
        }), 503

    return jsonify(response.json()), response.status_code


@client_bp.route("/client-api/leaves/<int:leave_id>", methods=["DELETE"])
def client_delete_leave(leave_id):
    if not session.get("access_token"):
        return jsonify({
            "status": "error",
            "message": "Please log in first."
        }), 401

    user = session.get("user", {})

    if user.get("role") != "Employee":
        return jsonify({
            "status": "error",
            "message": "Only employees can cancel leave requests."
        }), 403

    response = api_request(
        "DELETE",
        f"/leaves/{leave_id}"
    )

    if response is None:
        return jsonify({
            "status": "error",
            "message": "Backend API is unavailable."
        }), 503

    return jsonify(response.json()), response.status_code
