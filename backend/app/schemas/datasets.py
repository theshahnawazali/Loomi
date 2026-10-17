from pydantic import BaseModel

class DatasetId(BaseModel):
    project_id : int
    filename : str

class TargetColumn(BaseModel):
    dataset_id : str
    target : str

class UploadDatasets(BaseModel):
    filename : str
    id : str