import json
import pandas as pd
from sqlalchemy.orm import Session
from app.models import *
from app.database.celery_app import celery
from sqlalchemy import select
from app.database.connection import SessionLocal

@celery.task(max_retries=3)
def profileDF(
    dataset_id : int,
    df : pd.DataFrame,
):
    # JSON string ko Python dictionary mein convert karo
    df_dict = json.loads(df)

    # Dictionary ko DataFrame mein convert karo
    df = pd.DataFrame(
        data=df_dict["data"],
        columns=df_dict["columns"],
        index=df_dict["index"]
    )

    db = SessionLocal()

    try:
        dataset = db.scalar(
            select(Datasets).where(Datasets.id == dataset_id)
        )

        print("Dataset found:", dataset)

        if not dataset:
            raise ValueError(
                f"Dataset {dataset_id} not found"
            )

        row_count, column_count = df.shape

        dataset.row_count = row_count
        dataset.column_count = column_count

        db.add(dataset)

        NUMERICAL = ["int64", "float64", "float32", "int32"]



        for col in df.columns:
            null_count = int(df[col].isnull().sum())
            missing_count = int(df[col].isna().sum())
            unique_count = int(df[col].nunique())
            dtype = str(df[col].dtype)

            is_catogorical = False

            if dtype in NUMERICAL:
                if df[col].nunique() > 5:
                    is_catogorical = True

                

            profiling = DatasetConfigSchema(
                dataset_id=dataset_id,
                column_name=str(col),
                dtypes=dtype,
                missing_count=missing_count,
                unique_count=unique_count,
                null_count=null_count,
                is_categorical = is_catogorical
            )

            db.add(profiling)

        db.commit()

        return {
            "status": "success",
            "dataset_id": dataset_id,
            "rows": row_count,
            "columns": column_count,
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()