import io
import uuid
import pandas as pd
from io import StringIO
from pydantic import ValidationError
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.core.dependancies import get_current_user
from app.database.dependancies import get_db
from app.models import *
from app.database.connection import get_supabase
from app.tasks.profiling import profileDF
from app.schemas.datasets import DatasetId, TargetColumn
from sqlalchemy import select
from typing import Annotated
from app.database.connection import get_supabase
from app.core.limiter import limiter
from app.schemas import *
from app.core.dependancies import get_storage
from app.service.storage import StorageService


router = APIRouter(tags=["Datesets"])

@router.post("/projects/{project_id}/datasets")
@limiter.limit("5/minute")
async def upload_datasets(
    request : Request,
    data: Annotated[str, Form()],
    file : UploadFile = File(...),
    db : Session = Depends(get_db),
    storage: StorageService = Depends(get_storage),
    authorization = Depends(get_current_user)
):
    # 1. Parse and validate JSON form field
    try:
        data = UploadDatasets.model_validate_json(data)
    except ValidationError as exc:
        raise HTTPException(
            status_code=422,
            detail=exc.errors(),
        )

    # 2. Validate file extension
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are allowed.",
        )

    # 3. Read file and validate size
    content = await file.read()
    size_bytes = len(content)
    size_mb = size_bytes / (1024 * 1024)

    if size_mb >= 15:
        raise HTTPException(
            status_code=413,
            detail="File size exceeds the allowed limit.",
        )

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded CSV file is empty.",
        )

    # 4. Parse CSV
    try:
        csv_string = content.decode("utf-8-sig")
        df = pd.read_csv(StringIO(csv_string))
    except (UnicodeDecodeError, pd.errors.ParserError, pd.errors.EmptyDataError):
        raise HTTPException(
            status_code=400,
            detail="Invalid CSV file or unsupported encoding.",
        )

    # 5. Generate unique storage filename
    unique_name = f"{uuid.uuid4()}.csv"

    try:
        response = await storage.upload_dataset(
            path=unique_name,
            file=content,
            file_options={
                "content-type": "text/csv",
            }
        )

        # 7. Save dataset metadata in database
        dataset = Datasets(
            project_id=data.id,
            name=data.filename,
            file_path=unique_name,
            file_size=size_mb,
            row_count=0,
            column_count=0,
        )

        db.add(dataset)
        db.commit()
        db.refresh(dataset)

        # 8. Queue background profiling task
        task = profileDF.delay(
            dataset_id=dataset.id,
            df=df.to_json(orient="split"),
        )

        return {
            "success": True,
            "project_id": data.id,
            "dataset_id": dataset.id,
            "filename": dataset.name,
            "file_path": unique_name,
            "file_size_mb": size_mb,
            "row_count": len(df),
            "column_count": len(df.columns),
            "response": response,
            "task_id": task.id,
            "status": "queued",
        }

    except IntegrityError as e:
        db.rollback()
        error_msg = str(e.orig)

        if "uq_project_dataset_name" in error_msg:
            raise HTTPException(
                status_code=409,
                detail="Dataset name already exists in this project.",
            )

        elif "file_path" in error_msg:
            raise HTTPException(
                status_code=409,
                detail="File path already exists.",
            )

        raise HTTPException(
            status_code=400,
            detail="Database integrity error.",
        )

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to upload dataset.",
        )

    finally:
        await file.close()



@router.get("/datasets/{dataset_id}")
@limiter.limit("5/minute")
async def get_dataset_info(
    request : Request,
    dataset_id : str,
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
@limiter.limit("5/minute")
async def dataset_preview(
    request : Request,
    project_id : str,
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
@limiter.limit("5/minute")
async def full_dataset_preview(
    request : Request,
    project_id : str,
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
@limiter.limit("5/minute")
async def get_columns(
    request : Request,
    dataset_id : str,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    dataset = db.scalars(
        select(DatasetConfigSchema).where(DatasetConfigSchema.dataset_id == dataset_id)
    )

    if dataset:
        return [column.column_name for column in dataset]

@router.delete("/datasets/{dataset_id}")
@limiter.limit("5/minute")
async def delete_datasets(
    request : Request,
    dataset_id : str,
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
        ).all()

        for profile in profiles:
            db.delete(profile)

        db.delete(dataset)

        db.commit()

        return {
            "message" : "Dataset delete successfull.",
            "responce" : responce
        }

@router.post("/datasets/{dataset_id}/target")
@limiter.limit("5/minute")
async def target_column(
    request : Request,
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