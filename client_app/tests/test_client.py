import pytest
from client_app.app import create_app

@pytest.fixture()
def client():
    app = create_app()

    app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="test-client-secret-key"
    )

    with app.test_client() as test_client:
        yield test_client


def test_home_page_redirects_to_login(client):
    response = client.get("/")

    assert response.status_code == 302
    assert "/login" in response.location


def test_login_page_loads(client):
    response = client.get("/login")

    assert response.status_code == 200


def test_dashboard_redirects_without_login(client):
    response = client.get("/dashboard")

    assert response.status_code == 302
    assert "/login" in response.location


def test_logout_clears_session(client):
    with client.session_transaction() as session:
        session["access_token"] = "test-token"
        session["user"] = {
            "id": 2,
            "full_name": "Test Employee",
            "role": "Employee"
        }

    response = client.post("/logout")

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert "access_token" not in session
        assert "user" not in session
