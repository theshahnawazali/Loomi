import uuid
from app.database.base import Base
from sqlalchemy import String, Integer, ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID

class Models(Base):
    """Represents a user machine learning model stored in the database."""
    __tablename__ = "model"

    id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,server_default=text("gen_random_uuid()"))
    dataset_id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),ForeignKey("datasets.id"),nullable=True)
    model_name : Mapped[str] = mapped_column(String(255),nullable=False)
    unique_name : Mapped[str] = mapped_column(String(255),nullable=False,unique=True)
    scores : Mapped[dict | None] = mapped_column(JSONB,nullable=False,default=dict)

    training_id: Mapped[int] = mapped_column(
        ForeignKey("training.id")
    )

    training: Mapped["Training"] = relationship( # type: ignore
        "Training",
        back_populates="models"
    )