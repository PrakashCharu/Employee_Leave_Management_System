# AUTHENTICATION TESTS

def test_admin_login_success(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@test.com",
            "password": "AdminPass123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.get_json()


def test_employee_login_success(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "EmployeePass123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.get_json()


def test_login_invalid_password(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "WrongPassword"
        }
    )

    assert response.status_code == 401


def test_login_missing_fields(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "employee@test.com"}
    )

    assert response.status_code == 400


def test_current_user_with_token(client, employee_headers):
    response = client.get(
        "/api/auth/me",
        headers=employee_headers
    )

    assert response.status_code == 200


def test_current_user_without_token(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401

# LEAVE MANAGEMENT TESTS


def create_test_leave(client, headers):
    response = client.post(
        "/api/leaves",
        headers=headers,
        json={
            "leave_type": "Casual",
            "start_date": "2027-01-10",
            "end_date": "2027-01-12",
            "reason": "Personal work"
        }
    )

    return response


def get_leave_id(response):
    data = response.get_json()

    # Supports common API response formats.
    if isinstance(data, dict):
        if "id" in data:
            return data["id"]

        for key in ("leave", "leave_request", "data"):
            value = data.get(key)
            if isinstance(value, dict) and "id" in value:
                return value["id"]

    raise AssertionError(
        f"Could not find leave ID in response: {data}"
    )


def test_employee_create_leave(client, employee_headers):
    response = create_test_leave(client, employee_headers)

    assert response.status_code in (200, 201)


def test_employee_view_own_leaves(client, employee_headers):
    create_test_leave(client, employee_headers)

    response = client.get(
        "/api/leaves",
        headers=employee_headers
    )

    assert response.status_code == 200


def test_admin_view_all_leaves(client, admin_headers, employee_headers):
    create_test_leave(client, employee_headers)

    response = client.get(
        "/api/leaves",
        headers=admin_headers
    )

    assert response.status_code == 200


def test_employee_create_leave_without_token(client):
    response = client.post(
        "/api/leaves",
        json={
            "leave_type": "Casual",
            "start_date": "2027-01-10",
            "end_date": "2027-01-12",
            "reason": "Personal work"
        }
    )

    assert response.status_code == 401


def test_employee_invalid_leave_dates(client, employee_headers):
    response = client.post(
        "/api/leaves",
        headers=employee_headers,
        json={
            "leave_type": "Casual",
            "start_date": "2027-01-15",
            "end_date": "2027-01-10",
            "reason": "Invalid date range"
        }
    )

    assert response.status_code == 400


def test_employee_edit_pending_leave(client, employee_headers):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    response = client.put(
        f"/api/leaves/{leave_id}",
        headers=employee_headers,
        json={
            "leave_type": "Sick",
            "start_date": "2027-01-10",
            "end_date": "2027-01-12",
            "reason": "Updated reason"
        }
    )

    assert response.status_code == 200


def test_employee_cancel_pending_leave(client, employee_headers):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    response = client.delete(
        f"/api/leaves/{leave_id}",
        headers=employee_headers
    )

    assert response.status_code in (200, 204)


def test_employee_cannot_decide_leave(client, employee_headers):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    response = client.patch(
        f"/api/leaves/{leave_id}/decision",
        headers=employee_headers,
        json={
            "status": "Approved",
            "admin_comment": "Approved"
        }
    )
    assert response.status_code == 403

# SECURITY AND WORKFLOW TESTS


def test_employee_cannot_view_another_employees_leave(
    client, employee_headers, another_employee_token
):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    response = client.get(
        f"/api/leaves/{leave_id}",
        headers={
            "Authorization": f"Bearer {another_employee_token}"
        }
    )

    assert response.status_code in (403, 404)


def test_employee_cannot_edit_another_employees_leave(
    client, employee_headers, another_employee_token
):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    response = client.put(
        f"/api/leaves/{leave_id}",
        headers={
            "Authorization": f"Bearer {another_employee_token}"
        },
        json={
            "leave_type": "Sick",
            "start_date": "2027-01-10",
            "end_date": "2027-01-12",
            "reason": "Unauthorized update"
        }
    )

    assert response.status_code in (403, 404)


def test_admin_can_approve_pending_leave(
    client, employee_headers, admin_headers
):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    response = client.patch(
        f"/api/leaves/{leave_id}/decision",
        headers=admin_headers,
        json={
            "status": "Approved",
            "admin_comment": "Approved by administrator"
        }
    )

    assert response.status_code == 200


def test_employee_cannot_use_admin_decision_endpoint(
    client, employee_headers
):
    response = client.patch(
        "/api/leaves/999/decision",
        headers=employee_headers,
        json={
            "status": "Rejected",
            "admin_comment": "Test"
        }
    )

    assert response.status_code == 403

# ADDITIONAL BUSINESS RULE TESTS


def test_employee_cannot_edit_approved_leave(
    client, employee_headers, admin_headers
):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    # Admin approves the request first.
    approval = client.patch(
        f"/api/leaves/{leave_id}/decision",
        headers=admin_headers,
        json={"status": "Approved"}
    )
    assert approval.status_code == 200

    # Employee then attempts to edit it.
    response = client.put(
        f"/api/leaves/{leave_id}",
        headers=employee_headers,
        json={
            "leave_type": "Sick",
            "start_date": "2027-01-10",
            "end_date": "2027-01-12",
            "reason": "Trying to edit an approved request"
        }
    )

    assert response.status_code in (400, 403)


def test_employee_cannot_cancel_approved_leave(
    client, employee_headers, admin_headers
):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    approval = client.patch(
        f"/api/leaves/{leave_id}/decision",
        headers=admin_headers,
        json={"status": "Approved"}
    )
    assert approval.status_code == 200

    response = client.delete(
        f"/api/leaves/{leave_id}",
        headers=employee_headers
    )

    assert response.status_code in (400, 403)


def test_admin_cannot_decide_same_leave_twice(
    client, employee_headers, admin_headers
):
    created = create_test_leave(client, employee_headers)
    leave_id = get_leave_id(created)

    first_decision = client.patch(
        f"/api/leaves/{leave_id}/decision",
        headers=admin_headers,
        json={"status": "Approved"}
    )
    assert first_decision.status_code == 200

    second_decision = client.patch(
        f"/api/leaves/{leave_id}/decision",
        headers=admin_headers,
        json={"status": "Rejected"}
    )

    assert second_decision.status_code in (400, 403)
