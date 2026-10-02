from sqlalchemy import select
from app.database.connection import get_supabase, SessionLocal
from app.models import *
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import (
    StandardScaler,
    OneHotEncoder,
    OrdinalEncoder
)

class PreprocessingService:
    async def build_preprocessor(
        self,
        dataset_id : int
    ):
        try:
            db = SessionLocal()

            data = db.scalars(
                select(DatasetConfigSchema).where(DatasetConfigSchema.dataset_id == dataset_id)
            ).fetchall()

            if not data:
                return

            transformers = []

            for item in data:
                col = item.column_name

                config = item.config_json or {}

                imputation = config.get("imputation",{})
                encoding = config.get("encoding",{})

                impute_stretegy = (
                    imputation.get("strategy")
                    or item.user_impute_strategy
                )

                encode_strategy = (
                    encoding.get("strategy")
                    or item.user_encode_strategy
                )

                is_numeric = item.dtypes in ("int64", "float64")
                is_categorical = item.is_categorical or item.dtypes == "str"

                steps = []

                # Imputation
                if item.missing_count > 0 and impute_stretegy != None:
                    if impute_stretegy in ("mean", "median", "most_frequent"):
                        steps.append((
                            "imputer",
                            SimpleImputer(strategy=impute_stretegy)
                        ))
                    elif impute_stretegy == "constant":
                        fill_value = imputation.get("fill_value", "missing")
                        steps.append((
                            "imputer",
                            SimpleImputer(strategy="constant",fill_value=fill_value),
                        ))

                # Encoding
                if is_categorical:
                    if encode_strategy == "onehot":
                        steps.append((
                            "encoder",
                            OneHotEncoder(handle_unknown="ignore")
                        ))
                    elif encode_strategy == "ordinal":
                        steps.append((
                            "encoder",
                            OrdinalEncoder(handle_unknown="use_encoded_value",unknown_value=-1)
                        ))
                    elif encode_strategy in (None, "none"):
                        # Default encoding: categorical data ko OneHot karo
                        steps.append((
                            "encoder",
                            OneHotEncoder(handle_unknown="ignore")
                        ))
                        
                elif is_numeric:
                    steps.append((
                        "scaler",
                        StandardScaler()
                    ))

                if steps:
                    pipeline = Pipeline(steps)

                    transformers.append((
                        col,
                        pipeline,
                        [col]
                    ))

            return ColumnTransformer(
                transformers=transformers,
                remainder="drop"
            )

        finally:
            db.close()