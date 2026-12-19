# import io
# import asyncio
# import pandas as pd
# from datetime import datetime, timezone

# from app.database.celery_app import celery
# from app.database.connection import get_db, close_db
# from app.models import *
# from app.ml.handler import load_dataset
# from app.ml.trainer import Trainer

# from sqlalchemy import select

# @celery.task(max_retries=3)
# def run_training(training_id: str):
#     # 0. Create a new DB session (SessionLocal()). Request session will not work here.
#     db = get_db()
#     #    Pura kaam try / except / finally me rakho.

#     try:
#         print("Celery stared working")
#         # 1. training = db.get(Training, UUID(training_id)).
#         # If row does not found, return None
#         training = db.scalar(
#             select(Training).where(Training.id == training_id)
#         )

#         print("Phase 1")

#         if not training:
#             print("Training not found")
#             return None

#         print("Phase 2")
#         # 2. Status "running" karo: training.status = RUNNING,
#         #    started_at = now, celery_task_id = self.request.id, phir db.commit()
#         training.started_at = datetime.now(timezone.utc)

#         db.commit()

#         # 3. Dataset row nikalo: training.dataset (ya db.get(Dataset, training.dataset_id))

#         # 4. Dataset load karo: Supabase Storage se dataset.file_path download -> pd.read_csv -> df
#         df = asyncio.run(load_dataset(dataset_id=training.dataset_id))

#         print("Phase 3")
#         # 5. Config banao: training.preprocessing_config (snapshot) ->
#         #    PreprocessingConfig. Isme target column nahi hona chahiye, sirf features.
#         records = db.scalar(
#             select(DatasetConfigSchema).where(DatasetConfigSchema.dataset_id == training.dataset_id)
#         ).all()
#         print("Phase 4")

#         if not records:
#             print("records not found")
#             return None
#         print("Phase 5")

#         preprocessing_config = {
#             "columns" : [
#                 {
#                     "name": record.column_name,
#                     "dtype": record.dtypes,
#                     "user_impute_strategy": record.user_impute_strategy,
#                     "user_encode_strategy": record.user_encode_strategy,
#                     "is_categorical": record.is_categorical
#                 }

#                 for record in records
#             ]
#         }
#         print("Phase 6")

#         # 6. Trainer banao: Trainer(config, training.algorithm, training.target_column,
#         #    task=training.task, hyperparams=training.hyperparams,
#         #    test_size=training.test_size, random_state=training.random_state)
#         trainer = Trainer(
#             preprocessing_config=preprocessing_config,
#             algorithm=training.algorithm,
#             target=training.target_column,
#             task=training.task,
#             hyperparams=training.hyperparams,
#             test_size=training.test_size,
#             random_state=training.random_state
#         )
#         print("Phase 7")

#         # 7. result = trainer.train(df)
#         #    (andar split -> preprocess fit sirf train pe -> model fit -> train + test score)
#         result = trainer.train(df=df)
#         print("Phase 9")

#         # 8. Model file save karo: temp local path pe trainer.save(local_path)
#         trainer.save()
#         print("Phase 10")

#         # 9. Storage me upload karo (jaise models/{training_id}.joblib),
#         #    phir local temp file delete kar do.

#         # 10. Model row banao: Model(training_id=..., model_path=..., version=1)

#         # 11. Training row update karo: metrics = result["metrics"], n_train, n_test,
#         #     status = DONE, finished_at = now
#         training.finished_at = datetime.now(timezone.utc)
#         db.commit()

#         print("Phase 11")

#         # 12. db.commit()  

#     except Exception as e:
#         # 13. db.rollback() pehle, phir training dobara fetch karke
#         #     status = FAILED, error_message = str(e), finished_at = now, db.commit()
#         #     Local temp file bachi ho to wo bhi delete karo.
#         pass

#     finally:
#         # 14. Close db session. close_db()
#         close_db()


import logging
import uuid
from datetime import datetime, timezone

import asyncio
from sqlalchemy import select

from app.database.celery_app import celery
from app.database.connection import get_db, close_db
from app.models import *
from app.ml.handler import load_dataset
from app.ml.trainer import Trainer
from app.enum.training_enum import TrainingStatus

logger = logging.getLogger(__name__)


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
        df = asyncio.run(load_dataset(dataset_id=training.dataset_id))

        if df is None:
            raise ValueError(f"Could not load dataset {training.dataset_id}")


        # 5. Load the per-column configuration for this dataset.
        # IMPORTANT: use db.scalars(...).all(). db.scalar(...) returns ONE object,
        # which has no .all(), and that was the original bug.
        records = db.scalars(
            select(DatasetConfigSchema).where(
                DatasetConfigSchema.dataset_id == training.dataset_id
            )
        ).all()

        if not records:
            _mark_failed(db, training_uuid, "No column configuration found for dataset")
            return None

        # The target column must NOT be in the preprocessing config, only features.
        # Columns with is_feature=False (if you have that flag) are skipped too.
        preprocessing_config = {
            "columns": [
                {
                    "name": record.column_name,
                    "dtype": record.dtypes,
                    "user_impute_strategy": record.user_impute_strategy,
                    "user_encode_strategy": record.user_encode_strategy,
                    "is_categorical": record.is_categorical,
                }
                for record in records
                if record.column_name != training.target_column
                and getattr(record, "is_feature", True)
            ]
        }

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
        local_path = f"/tmp/model_{training.id}.joblib"
        trainer.save(local_path)  # save() needs a path, the original call had none

        # 9. TODO: upload local_path to storage (for example models/{training.id}.joblib),
        #    then delete the local file with os.remove(local_path).
        # 10. TODO: create the Model row (training_id, model_path, version=1) and db.add() it.

        # 11. Store results and mark the training as DONE.
        # training.metrics = result["metrics"]
        # training.n_train = result["n_train"]
        # training.n_test = result["n_test"]
        training.status = TrainingStatus.DONE
        training.finished_at = datetime.now(timezone.utc)
        db.commit()

    except Exception as e:
        # 12. NEVER use a bare `pass` here: it hides the real error.
        # logger.exception() prints the full traceback to the Celery worker log.
        logger.exception("Training %s failed", training_id)
        _mark_failed(db, training_uuid, str(e))

    finally:
        # 13. Always release the DB session, whatever happened above.
        close_db()