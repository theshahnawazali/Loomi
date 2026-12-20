from pydantic import BaseModel
from typing import Dict, Literal
from app.enum.table_enums import ImputeStrategy, EncodeStrategy

class Config(BaseModel):
    dataset_id : int
    config : Dict

class Training(BaseModel):
    dataset_id : int
    training_type : str
    algorithm : str


class ColumnConfig(BaseModel):
    name: str
    dtype: str                      # "int64"
    is_categorical: bool
    user_impute_strategy: ImputeStrategy = ImputeStrategy.NONE
    user_encode_strategy: EncodeStrategy = EncodeStrategy.NONE


class TrainRequest(BaseModel):
    algorithm : str
    target : str
    task: Literal["regression", "classification"] | None = None
    hyperparams : dict | None= None
    test_size : float = 0.2
    preprocessing_config : dict = {}