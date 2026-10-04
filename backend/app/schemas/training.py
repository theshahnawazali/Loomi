from pydantic import BaseModel
from typing import Dict

class Config(BaseModel):
    dataset_id : int
    config : Dict

class Training(BaseModel):
    dataset_id : int
    training_type : str
    algorithm : str
