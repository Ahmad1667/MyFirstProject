import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import get_db
from app.database import Base
from app.main import app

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
    assert response.json() == {"message": "My AI Development Environment is Ready."}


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
            "password": "TestPassword123456!",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["is_admin"] is False
    assert data["is_active"] is True
    assert "password" not in data
    assert "hashed_password" not in data


TEST_PASSWORD = "TestPassword123456!"


def register(name="Ahmad", email="ahmad@example.com"):
    response = client.post(
        "/users",
        json={
            "name": name,
            "email": email,
            "password": TEST_PASSWORD,
        },
    )
    assert response.status_code == 201
    return response.json()


def login(email="ahmad@example.com"):
    response = client.post(
        "/auth/login",
        json={"email": email, "password": TEST_PASSWORD},
    )
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def admin_headers():
    from app import models

    user = register("Admin", "admin@example.com")
    with TestingSessionLocal() as db:
        account = db.get(models.User, user["id"])
        account.is_admin = True
        db.commit()
    return login("admin@example.com")


def test_get_users():
    register()
    headers = admin_headers()
    response = client.get("/users", headers=headers)
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_user():
    user = register()
    response = client.get(f"/users/{user['id']}", headers=login())
    assert response.status_code == 200
    assert response.json()["email"] == user["email"]


def test_update_user():
    user = register()
    response = client.put(
        f"/users/{user['id']}",
        headers=login(),
        json={"name": "Updated", "email": "updated@example.com"},
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Updated"
    assert response.json()["email"] == "updated@example.com"


def test_delete_user():
    user = register()
    headers = admin_headers()
    response = client.delete(f"/users/{user['id']}", headers=headers)
    assert response.status_code == 200
    assert client.get(f"/users/{user['id']}", headers=headers).status_code == 404


def test_duplicate_email():
    register()
    response = client.post(
        "/users",
        json={
            "name": "Duplicate",
            "email": "ahmad@example.com",
            "password": TEST_PASSWORD,
        },
    )
    assert response.status_code == 409


def test_missing_user():
    headers = admin_headers()
    assert client.get("/users/999", headers=headers).status_code == 404
    assert client.delete("/users/999", headers=headers).status_code == 404
    response = client.put(
        "/users/999",
        headers=headers,
        json={"name": "A", "email": "a@example.com"},
    )
    assert response.status_code == 404


def test_invalid_email():
    response = client.post(
        "/users",
        json={
            "name": "A",
            "email": "invalid",
            "password": TEST_PASSWORD,
        },
    )
    assert response.status_code == 422


def test_login_and_profile():
    register()
    response = client.get("/auth/me", headers=login())
    assert response.status_code == 200
    assert response.json()["email"] == "ahmad@example.com"
    assert "hashed_password" not in response.json()


def test_wrong_password():
    register()
    response = client.post(
        "/auth/login",
        json={
            "email": "ahmad@example.com",
            "password": "WrongPassword",
        },
    )
    assert response.status_code == 401


def test_unauthenticated():
    assert client.get("/users").status_code == 401
    assert client.get("/auth/me").status_code == 401


def test_invalid_token():
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer invalid"},
    )
    assert response.status_code == 401


def test_user_permissions():
    register()
    other = register("Other", "other@example.com")
    headers = login()
    url = f"/users/{other['id']}"
    assert client.get("/users", headers=headers).status_code == 403
    assert client.get(url, headers=headers).status_code == 403
    assert client.delete(url, headers=headers).status_code == 403
    response = client.put(
        url,
        headers=headers,
        json={"name": "Changed", "email": "changed@example.com"},
    )
    assert response.status_code == 403


def test_password_is_hashed():
    from app import models
    from app.security import verify_password

    user = register()
    with TestingSessionLocal() as db:
        account = db.get(models.User, user["id"])
        assert account.hashed_password != TEST_PASSWORD
        assert account.hashed_password.startswith("$argon2id$")
        assert verify_password(TEST_PASSWORD, account.hashed_password)


def test_disabled_account():
    from app import models

    user = register()
    headers = login()
    with TestingSessionLocal() as db:
        account = db.get(models.User, user["id"])
        account.is_active = False
        db.commit()

    assert client.get("/auth/me", headers=headers).status_code == 401
    response = client.post(
        "/auth/login",
        json={
            "email": "ahmad@example.com",
            "password": TEST_PASSWORD,
        },
    )
    assert response.status_code == 401


def test_no_privilege_escalation():
    response = client.post(
        "/users",
        json={
            "name": "User",
            "email": "ahmad@example.com",
            "password": TEST_PASSWORD,
            "is_admin": True,
        },
    )
    assert response.status_code == 201
    assert response.json()["is_admin"] is False


def test_duplicate_commit_rolls_back():
    from fastapi import HTTPException

    from app import models
    from app.main import commit_user

    with TestingSessionLocal() as db:
        db.add(
            models.User(
                hashed_password="test-only-hash", name="A", email="a@example.com"
            )
        )
        db.commit()
        db.add(
            models.User(
                hashed_password="test-only-hash", name="B", email="a@example.com"
            )
        )
        with pytest.raises(HTTPException) as exc:
            commit_user(db, "a@example.com")
        assert exc.value.status_code == 409
        assert db.query(models.User).count() == 1


def test_update_duplicate_commit_rolls_back():
    from fastapi import HTTPException

    from app import models
    from app.main import commit_user

    with TestingSessionLocal() as db:
        db.add(
            models.User(
                hashed_password="test-only-hash", name="A", email="a@example.com"
            )
        )
        bob = models.User(
            hashed_password="test-only-hash", name="B", email="b@example.com"
        )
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
        db.add(
            models.User(
                hashed_password="test-only-hash", name=None, email="new@example.com"
            )
        )
        with pytest.raises(IntegrityError):
            commit_user(db, "new@example.com")
        assert db.query(models.User).count() == 0


def test_old_token_rejected_after_id_reuse():
    from datetime import UTC, datetime, timedelta

    import jwt

    from app.models import User
    from app.security import ALGORITHM, SECRET_KEY, create_access_token

    db = TestingSessionLocal()
    old = User(id=42, name="Old", email="old@example.com", hashed_password="x")
    db.add(old)
    db.commit()
    old_token = create_access_token(old.auth_id)
    now = datetime.now(UTC)
    legacy = jwt.encode(
        {"sub": "42", "iat": now, "exp": now + timedelta(minutes=10)},
        SECRET_KEY,
        algorithm=ALGORITHM,
    )
    db.delete(old)
    db.commit()
    new = User(id=42, name="New", email="new@example.com", hashed_password="x")
    db.add(new)
    db.commit()
    new_token = create_access_token(new.auth_id)
    db.close()
    for token, expected in ((old_token, 401), (legacy, 401), (new_token, 200)):
        response = client.get("/auth/me", headers={"Authorization": "Bearer " + token})
        assert response.status_code == expected
    assert response.json()["email"] == "new@example.com"
