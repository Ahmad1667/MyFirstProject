
import pytest
import app as app_module

from fastapi.testclient import TestClient

app = app_module.app
client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_users():
    app_module.users.clear()
    app_module.next_user_id = 1

    yield

    app_module.users.clear()
    app_module.next_user_id = 1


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

