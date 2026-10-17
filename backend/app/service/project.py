import uuid
from models import *
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from app.database.dependancies import get_db
from sqlalchemy.orm import Session

class ProjectService:
    def __init__(
        self,
        db : Session
    ):
        self.db = db

    def create_project(
        self,
        name : str,
        description : str
    ):
        name = name.strip()

        try:
            project = Projects(
                user_id = uuid.UUID(str(current_user.id)),
                project_name=name,
                description=description,
            )
    
            self.db.add(project)
            self.db.commit()
            self.db.refresh(project)
    
            return {
                "success" : True,
                "project_id" : project.id
            }
        except IntegrityError:
                self.db.rollback()
                raise HTTPException(
                    status_code=409,
                    detail="Project with this name aleready exist."
                )