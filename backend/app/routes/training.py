from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.dependancies import get_db
from app.core.dependancies import get_current_user
from app.models import *
from app.schemas.training import Config, TrainRequest
from app.ml.preprocessor import PreprocessingService
from app.preprocessing.engine.pipeline_builder import PipelineBuilder
from app.tasks.run_training import run_training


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


@router.get('/train')
async def train_model(
    db : Session = Depends(get_db)
):
    PipelineBuilder(database=db).build()

import uuid

@router.post("/projects/{dataset_id}/train")
def start_training(
    dataset_id: uuid.UUID,
    body: TrainRequest,
    # background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
    ):
        # validate: project user ka hai? dataset hai? target set hai?
        # training = Training(dataset_id=..., algorithm=body.algorithm,
        #                     hyperparams=body.hyperparams, status="queued")

        training = Training(
            dataset_id=dataset_id,
            algorithm=body.algorithm,
            target_column=body.target,
            task=body.task,
            hyperparams=body.hyperparams,
            test_size=body.test_size,
            preprocessing_config=body.preprocessing_config,
        )
        db.add(training); db.commit(); db.refresh(training)
        # background_tasks.add_task(run_training, training.id)   # sirf id pass karo
        task = run_training.delay(
            training_id=training.id
        )
        return {"training_id": training.id, "task_id" : task.id,"status": "queued"}