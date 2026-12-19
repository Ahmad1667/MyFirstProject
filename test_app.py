import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app as app_module
import models
from database import Base


SQLALCHEMY_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app_module.app.dependency_overrides[app_module.get_db] = override_get_db

client = TestClient(app_module.app)


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)

    yield

    Base.metadata.drop_all(bind=test_engine)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "My AI Development Environment is Ready."
    }


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_user():
    response = client.post(
        "/users",
        json={
            "name": "Ahmad",
            "email": "ahmad@example.com",
        },
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1


def test_get_users():
    client.post(
        "/users",
        json={
            "name": "Ahmad",
            "email": "ahmad@example.com",
        },
    )

    response = client.get("/users")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_user():
    client.post(
        "/users",
        json={
            "name": "Ahmad",
            "email": "ahmad@example.com",
        },
    )

    response = client.get("/users/1")

    assert response.status_code == 200
    assert response.json()["name"] == "Ahmad"


def test_update_user():
    client.post(
        "/users",
        json={
            "name": "Ahmad",
            "email": "ahmad@example.com",
        },
    )

    response = client.put(
        "/users/1",
        json={
            "name": "Ahmad Updated",
            "email": "ahmad.updated@example.com",
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Ahmad Updated"


def test_delete_user():
    client.post(
        "/users",
        json={
            "name": "Ahmad",
            "email": "ahmad@example.com",
        },
    )

    response = client.delete("/users/1")

    assert response.status_code == 200
    assert response.json()["message"] == "User deleted successfully"


def test_duplicate_email():
    client.post(
        "/users",
        json={
            "name": "Ahmad",
            "email": "ahmad@example.com",
        },
    )

    response = client.post(
        "/users",
        json={
            "name": "Ali",
            "email": "ahmad@example.com",
        },
    )

    assert response.status_code == 409
