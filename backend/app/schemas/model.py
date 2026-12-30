from uuid import UUID
from pydantic import BaseModel

class ChangeModelName(BaseModel):
    dataset_id : UUID
    unique_id : UUID
    name : str

class NewPrediction(BaseModel):
    dataset_id : UUID
    unique_id : UUID
    input_data : dict