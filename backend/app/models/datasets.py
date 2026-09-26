from app.database.base import Base
from sqlalchemy import Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

class Datasets(Base):
    """Represents a user datasets stored in the database."""
    __tablename__ = "datasets"

    id : Mapped[int] = mapped_column(Integer,primary_key=True, index=True)
    project_id : Mapped[int] = mapped_column(ForeignKey("projects.id"),nullable=False)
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