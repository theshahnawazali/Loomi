from app.database.base import Base
from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import JSONB

class Models(Base):
    """Represents a user machine learning model stored in the database."""
    __tablename__ = "model"

    id : Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    dataset_id : Mapped[int] = mapped_column(ForeignKey("datasets.id"),nullable=True)
    model_name : Mapped[str] = mapped_column(String(255),nullable=False)
    model_name : Mapped[str] = mapped_column(String(255),nullable=False,unique=True)
    scores : Mapped[dict | None] = mapped_column(JSONB,nullable=False,default=dict)