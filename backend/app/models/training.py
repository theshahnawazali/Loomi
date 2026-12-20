import enum
import uuid
from datetime import datetime
from typing import Any, Optional

from app.database.base import Base
from app.enum.training_enum import TrainingStatus

from sqlalchemy import DateTime, Enum, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Training(Base):
    __tablename__ = "training"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    dataset_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("datasets.id", ondelete="CASCADE"),
        index=True,
    )

    algorithm: Mapped[str] = mapped_column(String(50))
    task: Mapped[str] = mapped_column(String(20))
    target_column: Mapped[str] = mapped_column(String(255))
    hyperparams: Mapped[dict[str, Any]] = mapped_column(JSONB, default=dict)
    test_size: Mapped[float] = mapped_column(Float, default=0.2)
    random_state: Mapped[int] = mapped_column(Integer, default=42)
    preprocessing_config: Mapped[dict[str, Any]] = mapped_column(JSONB)

    status: Mapped[TrainingStatus] = mapped_column(
        Enum(TrainingStatus, native_enum=False, length=20),
        default=TrainingStatus.QUEUED,
        index=True,
    )
    metrics: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    n_train: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    n_test: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    finished_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    dataset: Mapped["Datasets"] = relationship(back_populates="trainings") # pyright: ignore[reportUndefinedVariable]
    models: Mapped[list["Models"]] = relationship( # pyright: ignore[reportUndefinedVariable]
        back_populates="training", cascade="all, delete-orphan"
    )