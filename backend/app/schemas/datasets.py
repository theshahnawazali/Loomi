from pydantic import BaseModel

class DatasetId(BaseModel):
    project_id : int
    filename : str

class TargetColumn(BaseModel):
    dataset_id : int
    target : str