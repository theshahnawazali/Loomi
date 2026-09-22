import io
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
from app.schemas.datasets import DatasetId, TargetColumn
from sqlalchemy import select
from app.database.connection import get_supabase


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


@router.get("/datasets/{dataset_id}")
async def get_dataset_info(
    dataset_id : int,
    db : Session = Depends(get_db),
    user = Depends(get_current_user),
):
    dataset = db.scalar(
        select(Datasets).where(Datasets.id == dataset_id)
    )

    if dataset:
        return {
            "id" : dataset.id,
            "name" : dataset.name,
            "rows" : dataset.row_count,
            "columns" : dataset.column_count,
            "size" : dataset.file_size
        }
    else:
        raise HTTPException(
            status_code=400,
            detail="No dataset found with this dataset id."
        )

@router.get("/datasets/{project_id}/preview")
async def dataset_preview(
    project_id : int,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    dataset = db.scalar(
        select(Datasets).where(Datasets.id == project_id)
    )

    if dataset:
        supabase =  await get_supabase()

        file_bytes = await supabase.storage.from_("datasets").download(dataset.file_path)
        df = pd.read_csv(io.BytesIO(file_bytes))

        preview = df.head(10).astype(object).where(
            pd.notna(df.head(10)), None
        ).to_dict(orient="records")

        return preview

    else:
        raise HTTPException(
            status_code=400,
            detail="No dataset found with this dataset id."
        )

@router.get("/project/{project_id}/datasets")
async def dataset_preview(
    project_id : int,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    dataset = db.scalar(
        select(Datasets).where(Datasets.id == project_id)
    )

    if dataset:
        supabase =  await get_supabase()

        file_bytes = await supabase.storage.from_("datasets").download(dataset.file_path)
        df = pd.read_csv(io.BytesIO(file_bytes))

        preview = df.astype(object).where(
            pd.notna(df.head(10)), None
        ).to_dict(orient="records")

        return preview

    else:
        raise HTTPException(
            status_code=400,
            detail="No dataset found with this dataset id."
        )

@router.get("/datasets/{dataset_id}/columns")
async def get_columns(
    dataset_id : int,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    dataset = db.scalars(
        select(DatasetConfigSchema).where(DatasetConfigSchema.dataset_id == dataset_id)
    )

    if dataset:
        return [column.column_name for column in dataset]

@router.delete("/datasets/{dataset_id}")
async def delete_datasets(
    dataset_id : int,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    dataset = db.scalar(
        select(Datasets).where(Datasets.id == dataset_id)
    )

    if dataset:
        supabase = await get_supabase()

        responce = await supabase.storage.from_("datasets").remove([dataset.file_path])

        profiles = db.scalars(
            select(DatasetConfigSchema).where(DatasetConfigSchema.dataset_id == dataset.id)
        )

        db.delete(profiles)
        db.delete(dataset)

        db.commit()

        return {
            "message" : "Dataset delete successfull.",
            "responce" : responce
        }

@router.post("/datasets/{dataset_id}/target")
async def target_column(
    data : TargetColumn,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    dataset = db.scalar(
        select(Datasets).where(Datasets.id == data.dataset_id)
    )

    if dataset:
        try:
            dataset.target_value = data.target
            db.add(dataset)
            db.commit()

            return {
                "message" : "Target column set succesfully."
            }
        except IntegrityError:
            db.rollback()
            return {
                "message" : "Target column set unsuccesfull."
            }