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
from app.service.projects import ProjectService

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

    user_id = authorization['user'].id

    responce = ProjectService(
        db=db
    ).create_project(
        id=user_id,
        name=project_name,
        description=data.description.strip()
    )

    return responce

from app.service.redis_service import RedisService
from app.database.connection import redis_client

@router.get("/projects")
@limiter.limit("5/minute")
async def get_all_projects(
    request : Request,
    authorization = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    projects = RedisService().get_project(authorization["user"].id)
    if(await RedisService().key_exit(authorization["user"].id)):
        return await RedisService().get_project(authorization["user"].id)

    
    responce = ProjectService(
        db=db
    ).return_all_project(
        id=authorization["user"].id
    )

    return responce

@router.get("/projects/{project_id}")
@limiter.limit("5/minute")
def specific_project(
    request : Request,
    project_id : str,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    responce = ProjectService(db=db).return_project_detail_with_id(id=authorization["user"].id, project_id=project_id)

    return responce

@router.patch("/projects/{id}/name")
@limiter.limit("5/minute")
def update_name(
    request : Request,
    project_id : str,
    name : str,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    responce = ProjectService(db=db).update_project_name(
        id=authorization["user"].id,
        name=name,
        project_id=project_id
    )

    return responce

@router.patch("/projects/{id}/description")
@limiter.limit("5/minute")
def update_description(
    request : Request,
    project_id : str,
    description : str,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    description = description.strip()

    responce = ProjectService(db=db).update_project_description(
        id=authorization["user"].id,
        project_id=project_id,
        description=description
    )

    return responce

@router.delete("/projects/{project_id}")
@limiter.limit("5/minute")
def delete_project(
    request : Request,
    project_id : str,
    authorization = Depends(get_current_user),
    db : Session = Depends(get_db)
):
    responce = ProjectService(db=db).delete_project(id=authorization["user"].id, project_id=project_id)

    return responce