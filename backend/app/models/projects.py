import uuid
from app.database.base import Base
from sqlalchemy import text
from sqlalchemy import Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID

class Projects(Base):
    """Represents a user projects stored in the database."""
    __tablename__ = "projects"

    id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,server_default=text("gen_random_uuid()"),)

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
    )
    project_name : Mapped[str] = mapped_column(String(255),nullable=False)
    description : Mapped[str] = mapped_column(String(255),nullable=True)
    created_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True),default=func.now())
    updated_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True),nullable=True)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "project_name",
            name="uq_user_project_name"
        ),
    )