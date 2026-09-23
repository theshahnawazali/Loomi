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

router = APIRouter(tags=["Project"])

@router.post("/projects")
@limiter.limit("5/minute")
def create_project(
    request : Request,
    data : ProjectDeatils,
    current_user = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    project_name = data.projectName.strip()

    if not project_name.strip():
        raise HTTPException(
            status_code=400,
            detail="Project name required."
        )

    try:
        project = Projects(
            user_id = current_user["user_id"],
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
    current_user = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    projects = db.scalars(
        select(Projects).where(Projects.user_id == current_user["user_id"])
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
    project_id : int,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == user["user_id"])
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
    project_id : int,
    name : str,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == user["user_id"])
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
    project_id : int,
    description : str,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    description = description.strip()

    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == user["user_id"])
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
    project_id : int,
    user = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    project = db.scalar(
        select(Projects).where(Projects.id == project_id and Projects.user_id == user["user_id"])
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
    