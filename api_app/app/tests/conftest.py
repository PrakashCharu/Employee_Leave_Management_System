import pytest
from app import create_app
from app.extensions import db
from app.models import Employee

@pytest.fixture()
def app():
    test_app = create_app()

    test_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        JWT_SECRET_KEY="test-jwt-secret-key-for-pytest-2026",
        SECRET_KEY="test-secret-key",
        WTF_CSRF_ENABLED=False
    )

    with test_app.app_context():
        db.create_all()

        admin = Employee(
            full_name="Test Admin",
            email="admin@test.com",
            role="Admin"
        )
        admin.set_password("AdminPass123")

        employee = Employee(
            full_name="Test Employee",
            email="employee@test.com",
            role="Employee"
        )
        employee.set_password("EmployeePass123")

        another_employee = Employee(
            full_name="Another Employee",
            email="another@test.com",
            role="Employee"
        )
        another_employee.set_password("AnotherPass123")

        db.session.add_all([
            admin,
            employee,
            another_employee
        ])
        db.session.commit()

        yield test_app

        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def admin_token(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "admin@test.com",
            "password": "AdminPass123"
        }
    )

    return response.get_json()["access_token"]


@pytest.fixture()
def employee_token(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "employee@test.com",
            "password": "EmployeePass123"
        }
    )

    return response.get_json()["access_token"]


@pytest.fixture()
def another_employee_token(client):
    response = client.post(
        "/api/auth/login",
        json={
            "email": "another@test.com",
            "password": "AnotherPass123"
        }
    )

    return response.get_json()["access_token"]


@pytest.fixture()
def employee_headers(employee_token):
    return {
        "Authorization": f"Bearer {employee_token}"
    }


@pytest.fixture()
def admin_headers(admin_token):
    return {
        "Authorization": f"Bearer {admin_token}"
    }
