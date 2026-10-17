import uuid
from app.database.base import Base
from sqlalchemy import Integer, String, DateTime,ForeignKey, text
from sqlalchemy.orm import Mapped, mapped_column
from app.enum.training_enum import ProblemType, Algorithms
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.dialects.postgresql import JSONB

class TrainingJobs(Base):
    """Represents a user training data stored in the database."""
    
    __tablename__ = "trainings"

    id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,server_default=text("gen_random_uuid()"))
    project_id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),ForeignKey("projects.id"),nullable=False)
    dataset_id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),ForeignKey("datasets.id"),nullable=False)
    target_column : Mapped[str] = mapped_column(String(255),nullable=False)
    problem_type : Mapped[ProblemType] = mapped_column(SQLEnum(ProblemType),nullable=False)
    model : Mapped[Algorithms] = mapped_column(SQLEnum(Algorithms),nullable=False)
    created_at : Mapped[DateTime] = mapped_column(DateTime(timezone=True),default=func.now()) 