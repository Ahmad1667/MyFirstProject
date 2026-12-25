from typing import ClassVar
from uuid import uuid4

from sqlalchemy import Boolean, Column, Integer, String, false, true

from app.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__: ClassVar[dict[str, bool]] = {"sqlite_autoincrement": True}

    id = Column(Integer, primary_key=True, index=True)
    auth_id = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid4()))
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, nullable=False, default=False, server_default=false())
    is_active = Column(Boolean, nullable=False, default=True, server_default=true())
