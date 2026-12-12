import pytest
from app import create_app
from app.extensions import db
from app.config import Config


class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-jwt-secret"
    MAIL_SUPPRESS_SEND = True


@pytest.fixture
def client():
    app = create_app(TestConfig)
    with app.app_context():
        db.drop_all()
        db.create_all()
    with app.test_client() as test_client:
        yield test_client


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.get_json()["status"] == "healthy"


def test_browser_landing_pages(client):
    root = client.get("/")
    assert root.status_code == 200
    assert b"Smart Hospital" in root.data
    assert client.get("/frontend/styles.css").status_code == 200
    assert client.get("/frontend/app.js").status_code == 200

    for path in ("/api",):
        response = client.get(path)
        assert response.status_code == 200
        assert response.get_json()["status"] == "running"


def test_register_and_login(client):
    registration = client.post("/api/auth/register", json={
        "name": "Test Patient",
        "email": "patient@example.com",
        "password": "password123",
        "role": "patient",
    })
    assert registration.status_code == 201

    login = client.post("/api/auth/login", json={
        "email": "patient@example.com",
        "password": "password123",
    })
    assert login.status_code == 200
    assert login.get_json()["access_token"]
