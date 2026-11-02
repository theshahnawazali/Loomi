import uuid
from datetime import datetime, timezone
from app.models import *
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from app.database.dependancies import get_db
from sqlalchemy.orm import Session
from sqlalchemy import select

class ProjectService:
    def __init__(
        self,
        db : Session
    ):
        self.db = db

    def create_project(
        self,
        id : str,
        name : str,
        description : str
    ):
        name = name.strip()

        try:
            project = Projects(
                user_id = id,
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

    def return_all_project(
        self,
        id : str,
    ):
        projects = self.db.scalars(
            select(Projects).where(Projects.user_id == id)
        )
    
        if projects:
            all_projects = projects.all()

            return all_projects
        else:
            return {
                "message" : "No projects are available at the moment. Please create a project to get started."
            }

    def return_project_detail_with_id(
        self,
        id : str,
        project_id : str
    ):
        project = self.db.scalar(
            select(Projects).where(Projects.id == project_id and Projects.user_id == id)
        )
    
        if project:
            return project
        else:
            return {
                "message" : "No project available."
            }

    def update_project_name(
        self,
        id : str,
        name : str,
        project_id : str
    ):
        project = self.db.scalar(
            select(Projects).where(Projects.id == project_id and Projects.user_id == id)
        )
        existing_project = self.db.scalar(
            select(Projects).where(
                Projects.user_id == id,
                Projects.project_name == name,
                Projects.id != project.id
            )
        )

        if existing_project:
            raise ValueError("Project name already exists")
    
        if project:
            project.project_name = name
            project.updated_at = datetime.now(timezone.utc)
            self.db.add(project)
            self.db.commit()
    
            return {
                "message" : "Name change successfull"
            }
        else:
            return {
                "message" : "No project available."
            }

    def update_project_description(
        self,
        id : str,
        project_id : str,
        description : str
    ):
        project = self.db.scalar(
            select(Projects).where(Projects.id == project_id and Projects.user_id == id)
        )
    
        if project:
            project.description = description
            project.updated_at = datetime.now(timezone.utc)
            self.db.add(project)
            self.db.commit()
    
            return {
                "message" : "Description change successfull"
            }
        else:
            return {
                "message" : "No project available."
            }

    def delete_project(
        self,
        id : str,
        project_id : str
    ):
        project = self.db.scalar(
            select(Projects).where(Projects.id == project_id and Projects.user_id == id)
        )
    
        if project:
            self.db.delete(project)
            self.db.commit()
    
            return {
                "message" : "Project delete successfull."
            }
        else:
            return {
                "message" : "Project Not found"
            }
        