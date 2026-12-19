from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr

app = FastAPI(
    title="MyFirstProject API",
    version="2.0.0"
)


class UserCreate(BaseModel):
    name: str
    email: EmailStr


class User(UserCreate):
    id: int


users: dict[int, User] = {}
next_user_id = 1


@app.get("/")
def read_root():
    return {
        "message": "My AI Development Environment is Ready."
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/users", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate):
    global next_user_id

    for user in users.values():
        if user.email == user_data.email:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

    user = User(
        id=next_user_id,
        name=user_data.name,
        email=user_data.email
    )

    users[next_user_id] = user
    next_user_id += 1

    return user


@app.get("/users", response_model=list[User])
def get_users():
    return list(users.values())


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    if user_id not in users:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return users[user_id]


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    if user_id not in users:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    del users[user_id]

    return {"message": "User deleted successfully"}

@app.put("/users/{user_id}", response_model=User)
def update_user(user_id: int, user_data: UserCreate):
    if user_id not in users:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    for existing_id, existing_user in users.items():
        if existing_id != user_id and existing_user.email == user_data.email:
            raise HTTPException(
                status_code=409,
                detail="Email already exists"
            )

    updated_user = User(
        id=user_id,
        name=user_data.name,
        email=user_data.email
    )

    users[user_id] = updated_user

    return updated_user
