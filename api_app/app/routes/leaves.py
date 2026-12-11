
from datetime import date
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db, cache
from app.models import Employee, LeaveRequest

leaves_bp = Blueprint("leaves", __name__, url_prefix="/api/leaves")


# -------------------- Helper functions --------------------

def get_logged_in_employee():
    """Return the employee associated with the current JWT."""
    employee_id = get_jwt_identity()
    return db.session.get(Employee, int(employee_id))


def serialize_leave(leave):
    """Convert a LeaveRequest object into JSON-friendly data."""
    return {
        "id": leave.id,
        "employee_id": leave.employee_id,
        "employee_name": leave.employee.full_name,
        "leave_type": leave.leave_type,
        "start_date": leave.start_date.isoformat(),
        "end_date": leave.end_date.isoformat(),
        "reason": leave.reason,
        "status": leave.status,
        "admin_comment": leave.admin_comment,
        "created_at": leave.created_at.isoformat()
    }


def parse_date(value):
    """Convert an ISO date string into a Python date."""
    if not isinstance(value, str):
        raise ValueError("Dates must be provided in YYYY-MM-DD format.")

    return date.fromisoformat(value)


def validate_leave_data(data, existing_leave=None, partial=False):
    """Validate leave request fields and return cleaned values."""

    if not isinstance(data, dict):
        raise ValueError("A valid JSON request body is required.")

    allowed_fields = {"leave_type", "start_date", "end_date", "reason"}
    unexpected_fields = set(data.keys()) - allowed_fields

    if unexpected_fields:
        raise ValueError(
            "You cannot modify these fields: "
            + ", ".join(sorted(unexpected_fields))
        )

    values = {
        "leave_type": existing_leave.leave_type if existing_leave else None,
        "start_date": existing_leave.start_date if existing_leave else None,
        "end_date": existing_leave.end_date if existing_leave else None,
        "reason": existing_leave.reason if existing_leave else None
    }

    required_fields = {"leave_type", "start_date", "end_date", "reason"}

    if not partial:
        missing = required_fields - set(data.keys())

        if missing:
            raise ValueError(
                "Missing required fields: " + ", ".join(sorted(missing))
            )

    for field in allowed_fields:
        if field in data:
            values[field] = data[field]

    if not isinstance(values["leave_type"], str) or not values["leave_type"].strip():
        raise ValueError("Leave type is required.")

    if not isinstance(values["reason"], str) or not values["reason"].strip():
        raise ValueError("Reason is required.")

    if len(values["leave_type"].strip()) > 50:
        raise ValueError("Leave type cannot exceed 50 characters.")

    if values["start_date"] is None or values["end_date"] is None:
        raise ValueError("Start date and end date are required.")

    if "start_date" in data:
        values["start_date"] = parse_date(data["start_date"])

    if "end_date" in data:
        values["end_date"] = parse_date(data["end_date"])

    if values["end_date"] < values["start_date"]:
        raise ValueError("End date cannot be earlier than start date.")

    values["leave_type"] = values["leave_type"].strip()
    values["reason"] = values["reason"].strip()

    return values


# -------------------- List leave requests --------------------

@leaves_bp.route("", methods=["GET"])
@jwt_required()
def get_leaves():

    employee = get_logged_in_employee()

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    status = request.args.get("status")
    employee_id = request.args.get("employee_id")

    if status and status not in ["Pending", "Approved", "Rejected"]:
        return jsonify({
            "status": "error",
            "message": "Invalid status filter."
        }), 400

    if employee_id:
        if employee.role != "Admin":
            current_app.logger.warning(
                "Unauthorized employee filter attempt: actor_id=%s",
                employee.id
            )
            return jsonify({
                "status": "error",
                "message": "You are not authorized to filter by employee."
            }), 403

        try:
            employee_id = int(employee_id)
        except (ValueError, TypeError):
            return jsonify({
                "status": "error",
                "message": "Employee ID must be a valid number."
            }), 400

    # Cache key is scoped to the user and applied filters.
    cache_key = (
        f"leave_list_{employee.id}_{employee.role}_"
        f"{status or 'all'}_{employee_id or 'all'}"
    )

    cached_data = cache.get(cache_key)

    if cached_data is not None:
        current_app.logger.info(
            "Leave list cache hit: actor_id=%s",
            employee.id
        )
        return jsonify(cached_data), 200

    current_app.logger.info(
        "Leave list cache miss: actor_id=%s",
        employee.id
    )

    query = LeaveRequest.query

    # Employees can only see their own requests.
    if employee.role == "Employee":
        query = query.filter_by(employee_id=employee.id)

    if status:
        query = query.filter_by(status=status)

    if employee_id:
        query = query.filter_by(employee_id=employee_id)

    leaves = query.order_by(LeaveRequest.created_at.desc()).all()

    response_data = {
        "status": "success",
        "count": len(leaves),
        "leaves": [serialize_leave(leave) for leave in leaves]
    }

    # Cache the response for 30 seconds.
    cache.set(cache_key, response_data, timeout=30)

    return jsonify(response_data), 200


# -------------------- Create leave request --------------------

@leaves_bp.route("", methods=["POST"])
@jwt_required()
def create_leave():

    employee = get_logged_in_employee()

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    if employee.role != "Employee":
        return jsonify({
            "status": "error",
            "message": "Only employees can create leave requests."
        }), 403

    try:
        data = request.get_json(silent=True)
        current_app.logger.info("Received leave data: %s", data)

        values = validate_leave_data(data)

        current_app.logger.info("Validated leave data: %s", values)
       

        leave = LeaveRequest(
            employee_id=employee.id,
            leave_type=values["leave_type"],
            start_date=values["start_date"],
            end_date=values["end_date"],
            reason=values["reason"],
            status="Pending"
        )

        db.session.add(leave)
        db.session.commit()

        current_app.logger.info(
            "Leave created: request_id=%s actor_id=%s",
            leave.id, employee.id
        )

        cache.clear()

        return jsonify({
            "status": "success",
            "message": "Leave request created successfully.",
            "leave": serialize_leave(leave)
        }), 201

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400


# -------------------- Get one leave request --------------------

@leaves_bp.route("/<int:leave_id>", methods=["GET"])
@jwt_required()
def get_leave(leave_id):

    employee = get_logged_in_employee()

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    leave = db.session.get(LeaveRequest, leave_id)

    if leave is None:
        return jsonify({
            "status": "error",
            "message": "Leave request not found."
        }), 404

    # Only Admin or the owner can view the request.
    if employee.role != "Admin" and leave.employee_id != employee.id:
        current_app.logger.warning(
            "Unauthorized leave access: request_id=%s actor_id=%s",
            leave_id, employee.id
        )
        return jsonify({
            "status": "error",
            "message": "You are not authorized to view this leave request."
        }), 403

    return jsonify({
        "status": "success",
        "leave": serialize_leave(leave)
    }), 200


# -------------------- Update a pending leave request --------------------

@leaves_bp.route("/<int:leave_id>", methods=["PUT", "PATCH"])
@jwt_required()
def update_leave(leave_id):

    employee = get_logged_in_employee()

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    leave = db.session.get(LeaveRequest, leave_id)

    if leave is None:
        return jsonify({
            "status": "error",
            "message": "Leave request not found."
        }), 404

    if employee.role != "Employee" or leave.employee_id != employee.id:
        return jsonify({
            "status": "error",
            "message": "You are not authorized to update this leave request."
        }), 403

    if leave.status != "Pending":
        return jsonify({
            "status": "error",
            "message": "Only pending leave requests can be updated."
        }), 400

    try:
        data = request.get_json(silent=True)

        values = validate_leave_data(
            data,
            existing_leave=leave,
            partial=(request.method == "PATCH")
        )

        leave.leave_type = values["leave_type"]
        leave.start_date = values["start_date"]
        leave.end_date = values["end_date"]
        leave.reason = values["reason"]

        db.session.commit()

        current_app.logger.info(
            "Leave updated: request_id=%s actor_id=%s",
            leave.id, employee.id
        )

        cache.clear()

        return jsonify({
            "status": "success",
            "message": "Leave request updated successfully.",
            "leave": serialize_leave(leave)
        }), 200

    except ValueError as error:
        return jsonify({
            "status": "error",
            "message": str(error)
        }), 400


# -------------------- Delete / cancel a pending leave request --------------------

@leaves_bp.route("/<int:leave_id>", methods=["DELETE"])
@jwt_required()
def delete_leave(leave_id):

    employee = get_logged_in_employee()

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    leave = db.session.get(LeaveRequest, leave_id)

    if leave is None:
        return jsonify({
            "status": "error",
            "message": "Leave request not found."
        }), 404

    if employee.role != "Employee" or leave.employee_id != employee.id:
        return jsonify({
            "status": "error",
            "message": "You are not authorized to cancel this leave request."
        }), 403

    if leave.status != "Pending":
        return jsonify({
            "status": "error",
            "message": "Only pending leave requests can be cancelled."
        }), 400

    db.session.delete(leave)
    db.session.commit()

    current_app.logger.info(
        "Leave cancelled: request_id=%s actor_id=%s",
        leave_id, employee.id
    )

    cache.clear()

    return jsonify({
        "status": "success",
        "message": "Leave request cancelled successfully."
    }), 200


# -------------------- Admin approve / reject decision --------------------

@leaves_bp.route("/<int:leave_id>/decision", methods=["PATCH"])
@jwt_required()
def decide_leave(leave_id):

    employee = get_logged_in_employee()

    if employee is None or not employee.is_active:
        return jsonify({
            "status": "error",
            "message": "User account not found or inactive."
        }), 401

    if employee.role != "Admin":
        return jsonify({
            "status": "error",
            "message": "Only administrators can approve or reject requests."
        }), 403

    leave = db.session.get(LeaveRequest, leave_id)

    if leave is None:
        return jsonify({
            "status": "error",
            "message": "Leave request not found."
        }), 404

    if leave.status != "Pending":
        return jsonify({
            "status": "error",
            "message": "Only pending requests can be approved or rejected."
        }), 400

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "A valid JSON request body is required."
        }), 400

    new_status = data.get("status")
    admin_comment = data.get("admin_comment", "")

    if new_status not in ["Approved", "Rejected"]:
        return jsonify({
            "status": "error",
            "message": "Decision must be Approved or Rejected."
        }), 400

    if not isinstance(admin_comment, str):
        return jsonify({
            "status": "error",
            "message": "Admin comment must be text."
        }), 400

    leave.status = new_status
    leave.admin_comment = admin_comment.strip() or None

    db.session.commit()

    current_app.logger.info(
        "Leave decision: request_id=%s actor_id=%s status=%s",
        leave.id, employee.id, new_status
    )

    cache.clear()

    return jsonify({
        "status": "success",
        "message": f"Leave request {new_status.lower()} successfully.",
        "leave": serialize_leave(leave)
    }), 200
