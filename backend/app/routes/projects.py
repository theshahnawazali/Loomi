import uuid
from fastapi import APIRouter, Depends, HTTPException, Request
from app.core.dependancies import get_current_user
from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database.dependancies import get_db
from app.models import *
from datetime import datetime, timezone
from app.schemas.projects import ProjectDeatils
from app.core.limiter import limiter
from sqlalchemy.dialects.postgresql import UUID

router = APIRouter(tags=["Project"])

@router.post("/projects")
@limiter.limit("5/minute")
def create_project(
    request : Request,
    data : ProjectDeatils,
    authorization = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    project_name = data.projectName.strip()

    if not project_name:
        raise HTTPException(
            status_code=400,
            detail="Project name required."
        )

    try:
        project = Projects(
            user_id = authorization['user'].id,
            project_name=project_name,
            description=data.description,
        )

        db.add(project)
        db.commit()
        db.refresh(project)

        return {
            "success" : True,
            "project_id" : project.id
        }
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Project with this name aleready exist."
        )

@router.get("/projects")
@limiter.limit("5/minute")
def get_all_projects(
    request : Request,
    authorization = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    projects = db.scalars(
        select(Projects).where(Projects.user_id == authorization["user"].id)
    )

    if projects:
        all_projects = projects.all()
        return all_projects
    else:
        return {
            "message" : "No projects are available at the moment. Please create a project to get started."
        }

@router.get("/projects/{project_id}")
@limiter.limit("5/minute")
def specific_project(
    request : Request,
    project_id : str,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == authorization["user"].id)
    )

    if project:
        return project
    else:
        return {
            "message" : "No project available."
        }

@router.patch("/projects/{id}/name")
@limiter.limit("5/minute")
def update_name(
    request : Request,
    project_id : str,
    name : str,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == authorization["user"].id)
    )

    if project:
        project.project_name = name
        project.updated_at = datetime.now(timezone.utc)
        db.add(project)
        db.commit()

        return {
            "message" : "Name change successfull"
        }
    else:
        return {
            "message" : "No project available."
        }

@router.patch("/projects/{id}/description")
@limiter.limit("5/minute")
def update_name(
    request : Request,
    project_id : str,
    description : str,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    description = description.strip()

    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == authorization["user"].id)
    )

    if project:
        project.description = description
        project.updated_at = datetime.now(timezone.utc)
        db.add(project)
        db.commit()

        return {
            "message" : "Description change successfull"
        }
    else:
        return {
            "message" : "No project available."
        }

@router.delete("/projects/{project_id}")
@limiter.limit("5/minute")
def delete_project(
    request : Request,
    project_id : str,
    authorization = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == authorization["user"].id)
    )

    if project:
        db.delete(project)
        db.commit()

        return {
            "message" : "Project delete successfull."
        }
    else:
        return {
            "message" : "Project Not found"
        }
    