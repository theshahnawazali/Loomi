from pydantic import BaseModel
from typing import Dict

class Config(BaseModel):
    dataset_id : int
    config : Dict