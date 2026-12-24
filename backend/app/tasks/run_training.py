import os
import uuid
from datetime import datetime, timezone

import asyncio
from sqlalchemy import select

from app.database.celery_app import celery
from app.database.connection import get_db, close_db
from app.models import *
from app.service.storage import StorageService
from app.ml.trainer import Trainer
from app.enum.training_enum import TrainingStatus
from app.tasks.async_runner import run_async
from app.core.logger import get_logger

logger = get_logger(__name__)


def _mark_failed(db, training_id: uuid.UUID, message: str) -> None:
    """Re-fetch the training row and mark it as FAILED.

    Used by every error path so a row can never stay stuck in RUNNING.
    """
    db.rollback()  # Clear any broken transaction state before writing again
    training = db.get(Training, training_id)
    if training is None:
        return
    training.status = TrainingStatus.FAILED
    training.error_message = message
    training.finished_at = datetime.now(timezone.utc)
    db.commit()


# bind=True gives access to `self`, which we need for self.request.id.
# max_retries is removed on purpose: a training failure (bad config, bad data)
# is deterministic, so retrying would only repeat the same error.
@celery.task(bind=True)
def run_training(self, training_id: str):
    db = get_db()
    training_uuid = uuid.UUID(str(training_id))  # Celery passes ids as strings
    storage = None 

    try:
        # 1. Load the training row. If it does not exist there is nothing to mark.
        training = db.get(Training, training_uuid)
        if training is None:
            logger.error("Training %s not found", training_id)
            return None

        # 2. Mark as RUNNING and record when it started and which Celery task owns it.
        training.status = TrainingStatus.RUNNING
        training.started_at = datetime.now(timezone.utc)
        training.celery_task_id = self.request.id
        db.commit()

        # 3 and 4. Download the dataset from storage and load it into a DataFrame.
        storage = run_async(StorageService.create_for_worker())   
        df = run_async(storage.load_dataset(dataset_id=training.dataset_id))

        if df is None:
            raise ValueError(f"Could not load dataset {training.dataset_id}")


        # 5. Load the per-column configuration for this dataset.
        # IMPORTANT: use db.scalars(...).all(). db.scalar(...) returns ONE object,
        # which has no .all(), and that was the original bug.
        records = db.scalar(
            select(Training).where(
                Training.id == training.id
            )
        )

        if not records:
            _mark_failed(db, training_uuid, "No column configuration found for dataset")
            return None

        # The target column must NOT be in the preprocessing config, only features.
        # Columns with is_feature=False (if you have that flag) are skipped too.
        # EXCLUDE = {"PassengerId", "Name", "Ticket", "Cabin"}

        preprocessing_config = records.preprocessing_config

        # preprocessing_config = {
        #     "columns": [
        #         {
        #             "name": record.column_name,
        #             "dtype": record.dtypes,
        #             "user_impute_strategy": record.user_impute_strategy,
        #             "user_encode_strategy": record.user_encode_strategy,
        #             "is_categorical": record.is_categorical,
        #         }
        #         for record in records
        #         if record.column_name != training.target_column
        #         and getattr(record, "is_feature", True)
        #         and record.column_name not in EXCLUDE
        #     ]
        # }

        # 6. Build the trainer. `hyperparams or {}` protects against None.
        # If Trainer expects a PreprocessingConfig object instead of a dict,
        # wrap it here: PreprocessingConfig(**preprocessing_config)
        trainer = Trainer(
            preprocessing_config=preprocessing_config,
            algorithm=training.algorithm,
            target=training.target_column,
            task=training.task,
            hyperparams=training.hyperparams or {},
            test_size=training.test_size,
            random_state=training.random_state,
        )

        # 7. Split, fit the preprocessor on train only, fit the model, score train and test.
        result = trainer.train(df=df)

        # 8. Save the pipeline and model to a temporary local file.
        local_path = f"/tmp/model_{training.id}.pkl"
        trainer.save(local_path)  # save() needs a path, the original call had none
        # run_async(train)
        logger.info("Saved model to %s (%d bytes)", local_path, os.path.getsize(local_path))


        # 9. TODO: upload local_path to storage (for example models/{training.id}.joblib),
        #    then delete the local file with os.remove(local_path).
        remote_path = f"{training.dataset_id}/{training.id}.pkl"
        model_path = run_async(storage.upload_model(local_path=local_path,remote_path=remote_path)) 
        os.remove(local_path)
        # 10. TODO: create the Model row (training_id, model_path, version=1) and db.add() it.
        model = Models(
            training_id=training.id,
            dataset_id=training.dataset_id,
            model_name=str(f"{training.id}.pkl"),
            scores=result["metrics"],
            unique_name=str(training.id)
        )

        db.add(model)

        # 11. Store results and mark the training as DONE.
        training.metrics = result["metrics"]
        training.n_train = result["n_train"]
        training.n_test = result["n_test"]
        training.status = TrainingStatus.DONE
        training.finished_at = datetime.now(timezone.utc)
        db.commit()

        return {
            "status" : training.status,
            "metrics" : training.metrics,
            "n_train" : training.n_train,
            "n_test" : training.n_test,
            # "save_responce" : responce
        }

    except Exception as e:
        # 12. NEVER use a bare `pass` here: it hides the real error.
        # logger.exception() prints the full traceback to the Celery worker log.
        logger.exception("Training %s failed", training_id)
        _mark_failed(db, training_uuid, str(e))

    finally:
        # 13. Always release the DB session, whatever happened above.
        close_db()
        if storage is not None:
            run_async(storage.close())
        
