import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base
from app.main import app, get_db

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


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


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


def test_missing_user():
    assert client.get("/users/999").status_code == 404
    assert client.delete("/users/999").status_code == 404
    response = client.put(
        "/users/999", json={"name": "A", "email": "a@example.com"}
    )
    assert response.status_code == 404


def test_invalid_email():
    response = client.post(
        "/users", json={"name": "A", "email": "invalid"}
    )
    assert response.status_code == 422


def test_duplicate_commit_rolls_back():
    from fastapi import HTTPException
    from app import models
    from app.main import commit_user

    with TestingSessionLocal() as db:
        db.add(models.User(name="A", email="a@example.com"))
        db.commit()
        db.add(models.User(name="B", email="a@example.com"))
        with pytest.raises(HTTPException) as exc:
            commit_user(db, "a@example.com")
        assert exc.value.status_code == 409
        assert db.query(models.User).count() == 1


def test_update_duplicate_commit_rolls_back():
    from fastapi import HTTPException
    from app import models
    from app.main import commit_user

    with TestingSessionLocal() as db:
        db.add(models.User(name="A", email="a@example.com"))
        bob = models.User(name="B", email="b@example.com")
        db.add(bob)
        db.commit()
        bob_id = bob.id
        bob.email = "a@example.com"
        with pytest.raises(HTTPException) as exc:
            commit_user(db, "a@example.com", bob_id)
        assert exc.value.status_code == 409
        assert db.get(models.User, bob_id).email == "b@example.com"


def test_other_integrity_errors_propagate():
    from sqlalchemy.exc import IntegrityError
    from app import models
    from app.main import commit_user

    with TestingSessionLocal() as db:
        db.add(models.User(name=None, email="new@example.com"))
        with pytest.raises(IntegrityError):
            commit_user(db, "new@example.com")
        assert db.query(models.User).count() == 0

