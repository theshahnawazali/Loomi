import uuid
from app.database.base import Base
from sqlalchemy import text, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID

class Datasets(Base):
    """Represents a user datasets stored in the database."""
    __tablename__ = "datasets"

    id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,server_default=text("gen_random_uuid()"))
    project_id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),ForeignKey("projects.id"),nullable=False)
    name : Mapped[str] = mapped_column(String(100),nullable=False)
    file_path : Mapped[str] = mapped_column(String(255),nullable=False,unique=True)
    file_size : Mapped[int] = mapped_column(Integer,nullable=False)
    row_count : Mapped[int] = mapped_column(Integer,nullable=False)
    column_count : Mapped[int] = mapped_column(Integer,nullable=False)
    target_value : Mapped[str] = mapped_column(String(255),nullable=True)
    created_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True),default=func.now())

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "name",
            name="uq_project_dataset_name"
        ),
    )

    trainings: Mapped[list["Training"]] = relationship( # type: ignore
        "Training",
        back_populates="dataset"
    )