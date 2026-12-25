from fastapi import FastAPI, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models, schemas
from app.auth import AdminUser, CurrentUser, DatabaseSession
from app.routers.auth import router as auth_router
from app.security import hash_password

app = FastAPI(
    title="MyFirstProject API",
    version="4.0.0",
)

app.include_router(auth_router)


def commit_user(db: Session, email: str, excluded_id: int | None = None):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        query = db.query(models.User).filter(models.User.email == email)
        if excluded_id is not None:
            query = query.filter(models.User.id != excluded_id)
        if query.first():
            raise HTTPException(
                status_code=409,
                detail="Email already exists",
            ) from None
        raise


def check_user_access(user_id: int, current_user: models.User):
    if current_user.id != user_id and not current_user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Access denied",
        )


@app.get("/")
def read_root():
    return {"message": "My AI Development Environment is Ready."}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/users", response_model=schemas.UserResponse, status_code=201)
def create_user(user_data: schemas.UserCreate, db: DatabaseSession):
    existing_user = (
        db.query(models.User).filter(models.User.email == user_data.email).first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already exists",
        )

    user = models.User(
        name=user_data.name,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        is_admin=False,
        is_active=True,
    )

    db.add(user)
    commit_user(db, user_data.email)
    db.refresh(user)

    return user


@app.get("/users", response_model=list[schemas.UserResponse])
def get_users(db: DatabaseSession, admin: AdminUser):
    return db.query(models.User).all()


@app.get("/users/{user_id}", response_model=schemas.UserResponse)
def get_user(
    user_id: int,
    db: DatabaseSession,
    current_user: CurrentUser,
):
    check_user_access(user_id, current_user)
    user = db.get(models.User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return user


@app.put("/users/{user_id}", response_model=schemas.UserResponse)
def update_user(
    user_id: int,
    user_data: schemas.UserUpdate,
    db: DatabaseSession,
    current_user: CurrentUser,
):
    check_user_access(user_id, current_user)
    user = db.get(models.User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    existing_user = (
        db.query(models.User)
        .filter(
            models.User.email == user_data.email,
            models.User.id != user_id,
        )
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already exists",
        )

    user.name = user_data.name
    user.email = user_data.email

    commit_user(db, user_data.email, user_id)
    db.refresh(user)

    return user


@app.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: DatabaseSession,
    admin: AdminUser,
):
    user = db.get(models.User, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_admin:
        raise HTTPException(
            status_code=403,
            detail="Cannot delete administrator account",
        )

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}
