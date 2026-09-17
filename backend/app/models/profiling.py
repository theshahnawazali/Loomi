from app.database.base import Base
from sqlalchemy import Integer, String, ForeignKey
from sqlalchemy.orm import Mapped,mapped_column

class DatasetProfiling(Base):
    __tablename__ = "profiling"

    id : Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    dataset_id : Mapped[int] = mapped_column(ForeignKey("datasets.id"),nullable=False)
    column_name : Mapped[str] = mapped_column(String(255),nullable=False)
    dtypes : Mapped[str] = mapped_column(String(50),nullable=False)
    missing_count : Mapped[int] = mapped_column(Integer,nullable=False)
    unique_count : Mapped[int] = mapped_column(Integer,nullable=False)
    null_count : Mapped[int] = mapped_column(Integer,nullable=False)