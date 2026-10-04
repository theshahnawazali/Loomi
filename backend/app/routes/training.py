from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.dependancies import get_db
from app.core.dependancies import get_current_user
from app.models import *
from app.schemas.training import Config
from app.ml.preprocessor import PreprocessingService


router = APIRouter(tags=["Training"])

@router.post("/training/{dataset_id}/preprocessing")
async def preprocessing(
    data : Config,
    db : Session = Depends(get_db),
    user = Depends(get_current_user)
):
    profile = db.scalars(
        select(DatasetConfigSchema).where(
            DatasetConfigSchema.dataset_id == data.dataset_id
        )
    ).fetchall()

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="No dataset found with this dataset id."
        )

    try:
        config_columns = list(data.config.keys())

        for dataset in profile:
            if dataset.column_name in config_columns:
                dataset.config_json = data.config[dataset.column_name]
                dataset.user_impute_strategy = data.config[dataset.column_name]["imputation"]["strategy"]
                dataset.user_encode_strategy = data.config[dataset.column_name]["encoding"]["strategy"]
                db.add(dataset)

        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Configuration could not be saved due to a data conflict."
        )


@router.get("/training")
async def get_data(
    dataset_id : int
):
    data = await PreprocessingService().build_preprocessor(dataset_id)

    # service = PreprocessingService().categorize_for_preprocessing(data)

    return data