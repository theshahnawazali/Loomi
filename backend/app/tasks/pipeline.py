import pandas as pd
from io import BytesIO
import uuid
from app.database.celery_app import celery
from app.ml.preprocessor import PreprocessingService
from sklearn.pipeline import Pipeline
from app.ml.models.factory import get_model
from app.models import *
from sqlalchemy import select
from app.database.connection import get_supabase, SessionLocal
from sklearn.model_selection import train_test_split


class TrainModel:
    @staticmethod
    @celery.task(max_retries=3)
    async def supervised(
        type : str,
        dataset_id : int,
        algorithm : str,
        params : dict = {}
    ):
        try:
            supabase = get_supabase()
            db = SessionLocal()

            dataset = db.scalar(
                select(Datasets).where(Datasets.id == dataset_id)
            )

            if not dataset:
                return "Not dataset found with this dataset"

            response = supabase.storage.from_("datasets").download(f"{dataset.file_path}.csv")

            df = pd.read_csv(BytesIO(response))

            X = df.drop(columns=[dataset.target_value])
            y = df[dataset.target_value]

            X_train, _ , X_test, _ = train_test_split(
                X,
                y,
                test_size=0.2,
                random_state=42
            )

            preprocessor = PreprocessingService().build_preprocessor(dataset_id=dataset_id)

            
            if algorithm in ("linear", "decision_tree"):
                model = get_model(
                    model=algorithm,
                    task_type=type,
                    params=params
                )

                pipeline = Pipeline([
                    ("preprocessor", preprocessor),
                    ("model", model)
                ])

                pipeline.fit(X_train,X_test)

                unique_name = f"{uuid.uuid4()}"

                job = TrainingJobs(
                    project_id=dataset.project_id,
                    dataset_id=dataset.id,
                    target_column=dataset.target_value,
                    problem_type=type,
                    model=algorithm,
                )

                db.add(job)

                save_model = Models(
                    dataset_id=dataset.id,
                    model_name=None,
                    model_path=unique_name,
                )

                db.add(save_model)

                db.commit()

                return {
                    "message" : "model train and saved successfully."
                }

        finally:
            db.close()

    @staticmethod
    @celery.task(max_retries=3)
    def unsupervised():
        pass