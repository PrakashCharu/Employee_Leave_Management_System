from app.extensions import db
from flask import Blueprint, request, jsonify
from flask_jwt_extended import (create_access_token,jwt_required,get_jwt_identity)
from app.models import Employee
from flask import Blueprint, request, jsonify, current_app

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")

# -------------------------------------------------
# EMPLOYEE AND ADMIN LOGIN
# -------------------------------------------------

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "A valid JSON request body is required."
        }), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password are required."
        }), 400

    # Find employee by email
    employee = Employee.query.filter_by(
        email=email
    ).first()

    # Verify account and password
    if (
        employee is None
        or not employee.check_password(password)
    ):
        current_app.logger.warning("Failed login attempt for email: %s",email)
        
        return jsonify({
            "status": "error",
            "message": "Invalid email or password."
        }), 401

    # Check whether account is active
    if not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "Your account is inactive."
        }), 403

    # Generate JWT access token
    access_token = create_access_token(
        identity=str(employee.id),
        additional_claims={
            "role": employee.role
        }
    )

    current_app.logger.info(
    "Successful login: employee_id=%s role=%s",
    employee.id,
    employee.role
)

    return jsonify({
        "status": "success",
        "message": "Login successful.",
        "access_token": access_token,
        "user": {
            "id": employee.id,
            "full_name": employee.full_name,
            "email": employee.email,
            "role": employee.role
        }
    }), 200


# -------------------------------------------------
# GET CURRENTLY AUTHENTICATED USER
# -------------------------------------------------

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def current_user():

    employee_id = get_jwt_identity()

    employee = db.session.get(Employee, int(employee_id))

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    return jsonify({
        "status": "success",
        "user": {
            "id": employee.id,
            "full_name": employee.full_name,
            "email": employee.email,
            "role": employee.role
        }
    }), 200
