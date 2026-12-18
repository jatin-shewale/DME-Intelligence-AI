from fastapi.testclient import TestClient

from app.core.db import Base, engine
from app.main import app


def setup_module():
    Base.metadata.create_all(bind=engine)


def test_health():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_register_and_login():
    with TestClient(app) as client:
        register = client.post("/api/v1/auth/register", json={
            "organization_name": "Test Organization",
            "organization_slug": "test-org",
            "email": "admin@test.example",
            "password": "TestPassword123!",
            "full_name": "Test Admin",
        })
        assert register.status_code in (201, 409)
        login = client.post("/api/v1/auth/login", json={
            "email": "admin@test.example",
            "password": "TestPassword123!",
        })
        assert login.status_code == 200
        token = login.json()["access_token"]
        me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
