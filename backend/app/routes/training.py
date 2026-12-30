from fastapi import APIRouter, Depends, HTTPException,Request
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.database.dependancies import get_db
from app.core.dependancies import get_current_user
from app.models import *
from app.schemas.training import Config, TrainRequest
from app.preprocessing.engine.pipeline_builder import PipelineBuilder
from app.tasks.run_training import run_training
from app.tasks.save_config import save_configurations
import uuid
from app.core.limiter import limiter

router = APIRouter(tags=["Training"])


@router.post("/projects/{dataset_id}/train")
@limiter.limit("5/minute")
def start_training(
    request : Request,
    dataset_id: uuid.UUID,
    body: TrainRequest,
    db: Session = Depends(get_db),
    authorization = Depends(get_current_user),
    ):
        # validate: project user ka hai? dataset hai? target set hai?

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

        task = run_training.delay(
            training_id=training.id
        )

        # config_task = save_configurations.delay(
        #         config=body.preprocessing_config,
        #         dataset_id=dataset_id
        # )
        
        return {"training_id": training.id, "task_id" : task.id,"status": "queued"}
        # return {
        #         "task_id" : config_task.id,
        # }