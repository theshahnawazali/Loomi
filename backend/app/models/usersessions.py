from app.database.base import Base
from sqlalchemy import String, Integer, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy.sql import func

class UserSessions(Base):
    """Represents a user sessions stored in the database."""
    __tablename__ = "sessions"

    id : Mapped[int] = mapped_column(Integer,primary_key=True, index=True)
    user_id : Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    refresh_token_hash : Mapped[str] = mapped_column(String(255),nullable=False)
    created_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True), default=func.now())
    expired_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True),nullable=True)
    revoke : Mapped[bool] = mapped_column(Boolean,nullable=False,default=False)