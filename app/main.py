from sqlalchemy.exc import IntegrityError
from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import Base, SessionLocal, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="MyFirstProject API",
    version="3.0.0",
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def commit_user(db: Session, email: str, excluded_id: int | None = None):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        query = db.query(models.User).filter(models.User.email == email)
        if excluded_id is not None:
            query = query.filter(models.User.id != excluded_id)
        if query.first():
            raise HTTPException(status_code=409, detail="Email already exists")
        raise


@app.get("/")
def read_root():
    return {
        "message": "My AI Development Environment is Ready."
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/users", response_model=schemas.UserResponse, status_code=201)
def create_user(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    existing_user = (
        db.query(models.User)
        .filter(models.User.email == user_data.email)
        .first()
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already exists",
        )

    user = models.User(
        name=user_data.name,
        email=user_data.email,
    )

    db.add(user)
    commit_user(db, user_data.email)
    db.refresh(user)

    return user


@app.get("/users", response_model=list[schemas.UserResponse])
def get_users(db: Session = Depends(get_db)):
    return db.query(models.User).all()


@app.get("/users/{user_id}", response_model=schemas.UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = (
        db.query(models.User)
        .filter(models.User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    return user


@app.put("/users/{user_id}", response_model=schemas.UserResponse)
def update_user(
    user_id: int,
    user_data: schemas.UserCreate,
    db: Session = Depends(get_db),
):
    user = (
        db.query(models.User)
        .filter(models.User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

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
def delete_user(user_id: int, db: Session = Depends(get_db)):
    user = (
        db.query(models.User)
        .filter(models.User.id == user_id)
        .first()
    )

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found",
        )

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}
