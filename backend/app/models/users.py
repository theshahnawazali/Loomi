from app.database.base import Base
from sqlalchemy import String, Integer, DateTime
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy.sql import func
from pydantic import EmailStr


class User(Base):
    """Represents a user account stored in the database."""
    
    __tablename__ = "users"

    id : Mapped[int] = mapped_column(Integer,primary_key=True, index=True)
    name : Mapped[str] = mapped_column(String(100),nullable=False)
    email : Mapped[EmailStr] = mapped_column(String(255),unique=True,nullable=False)
    password : Mapped[str] = mapped_column(String(100),nullable=False)
    created_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True),default=func.now())