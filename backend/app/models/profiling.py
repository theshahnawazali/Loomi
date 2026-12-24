import uuid
from app.database.base import Base
from sqlalchemy import Integer, String, ForeignKey, Boolean, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import Enum as SQLEnum
from app.enum.table_enums import ImputeStrategy,EncodeStrategy
from sqlalchemy.dialects.postgresql import JSONB

class DatasetConfigSchema(Base):
    """Represents a user datasets profile stored in the database."""
    __tablename__ = "profiling"

    id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),primary_key=True,server_default=text("gen_random_uuid()"),)
    dataset_id : Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True),ForeignKey("datasets.id", ondelete="CASCADE"),nullable=False)
    column_name : Mapped[str] = mapped_column(String(255),nullable=False)
    dtypes : Mapped[str] = mapped_column(String(50),nullable=False)
    missing_count : Mapped[int] = mapped_column(Integer,nullable=False)
    unique_count : Mapped[int] = mapped_column(Integer,nullable=False)
    null_count : Mapped[int] = mapped_column(Integer,nullable=False)
    user_impute_strategy : Mapped[ImputeStrategy] = mapped_column(SQLEnum(ImputeStrategy),nullable=True,default=ImputeStrategy.NONE)
    user_encode_strategy : Mapped[EncodeStrategy] = mapped_column(SQLEnum(EncodeStrategy),nullable=True,default=EncodeStrategy.NONE)
    user_scale_stretegy : Mapped[bool] = mapped_column(Boolean,nullable=True,default=False)
    is_categorical : Mapped[Boolean] = mapped_column(Boolean,nullable=True)
    config_json : Mapped[dict | None] = mapped_column(JSONB,nullable=True,default=dict)