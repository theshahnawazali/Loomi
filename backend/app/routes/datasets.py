import uuid
import pandas as pd
from io import StringIO
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.dependancies import get_current_user
from app.database.dependancies import get_db
from app.models import *
from app.database.connection import get_supabase
from app.tasks.profiling import profileDF


router = APIRouter(tags=["Datesets"])

@router.post("/projects/{project_id}/datasets")
async def upload_datasets(
    filename : str,
    project_id : int,
    file : UploadFile = File(...),
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed."
        )

    content = await file.read()

    size_bytes = len(content)
    size_mb = size_bytes / (1024 * 1024)

    if size_mb >= 15:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the allowed limit."
        )
    
    unique_name = f"{uuid.uuid4()}.{file.filename.split('.')[-1]}"

    csv_string = content.decode("utf-8")
    df = pd.read_csv(StringIO(csv_string))


    try:
        supabase = await get_supabase()

        responce = await supabase.storage.from_("datasets").upload(
            path=unique_name,
            file=content,
            file_options={
                "content-type": "text/csv"
                }
            )
        
        dataset = Datasets(
            project_id = project_id,
            name = filename,
            file_path = unique_name,
            file_size = size_mb,
            row_count = 0,
            column_count = 0
        )

        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        task = profileDF.delay(
            dataset_id=dataset.id,
            df=df.to_json(orient="split"),
        )

        return {
            "success" : True,
            "project_id" : dataset.id,
            "responce" : responce,
            "task_id": task.id,
            "status": "queued"
        }
    except IntegrityError as e:
        db.rollback()
        error_msg = str(e.orig)

        if "uq_project_dataset_name" in error_msg:
            raise HTTPException(
                status_code=409,
                detail="Dataset name already exists in this project."
            )

        elif "file_path" in error_msg:
            raise HTTPException(
                status_code=409,
                detail="File path already exists."
            )

        raise HTTPException(
            status_code=400,
            detail="Database integrity error."
        )