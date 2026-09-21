from app.database.base import Base
from sqlalchemy import Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import Mapped,mapped_column
from sqlalchemy import Enum as SQLEnum
from app.table_enums import ImputeStrategy,EncodeStrategy
from sqlalchemy.dialects.postgresql import JSONB

class DatasetConfigSchema(Base):
    __tablename__ = "profiling"

    id : Mapped[int] = mapped_column(Integer,primary_key=True,index=True)
    dataset_id : Mapped[int] = mapped_column(ForeignKey("datasets.id"),nullable=False)
    column_name : Mapped[str] = mapped_column(String(255),nullable=False)
    dtypes : Mapped[str] = mapped_column(String(50),nullable=False)
    missing_count : Mapped[int] = mapped_column(Integer,nullable=False)
    unique_count : Mapped[int] = mapped_column(Integer,nullable=False)
    null_count : Mapped[int] = mapped_column(Integer,nullable=False)
    user_impute_strategy : Mapped[ImputeStrategy] = mapped_column(SQLEnum(ImputeStrategy),nullable=True,default=ImputeStrategy.NONE)
    user_encode_strategy : Mapped[EncodeStrategy] = mapped_column(SQLEnum(EncodeStrategy),nullable=True,default=EncodeStrategy.NONE)
    is_categorical : Mapped[Boolean] = mapped_column(Boolean,nullable=True)
    config_json : Mapped[dict | None] = mapped_column(JSONB,nullable=True,default=dict)



    # {
    # "config_json": {
    #     "Age": {
    #     "imputation": {
    #         "strategy": "mean",
    #         "fill_with_0": false
    #     },
    #     "encoding": {
    #         "strategy": null
    #     }
    #     },
    #     "Gender": {
    #     "imputation": {
    #         "strategy": "most_frequent",
    #         "fill_with_0": false
    #     },
    #     "encoding": {
    #         "strategy": "onehot",
    #         "handle_unknown": "ignore"
    #     }
    #     }
    # }
    # }