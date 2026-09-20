from pydantic import BaseModel

class ProjectDeatils(BaseModel):
    projectName : str
    description : str = None