from fastapi import APIRouter, HTTPException

from app import models, schemas
from app.auth import CurrentUser, DatabaseSession
from app.security import (
    create_access_token,
    hash_password,
    verify_password,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

DUMMY_HASH = hash_password("DummyPasswordForTimingOnly")


@router.post("/login", response_model=schemas.Token)
def login(credentials: schemas.UserLogin, db: DatabaseSession):
    user = db.query(models.User).filter(models.User.email == credentials.email).first()

    stored_hash = user.hashed_password if user else DUMMY_HASH
    valid_password = verify_password(credentials.password, stored_hash)

    if not user or not valid_password or not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return schemas.Token(
        access_token=create_access_token(user.auth_id),
    )


@router.get("/me", response_model=schemas.UserResponse)
def read_current_user(user: CurrentUser):
    return user
