import pandas as pd
import joblib
import logging

from sklearn.model_selection import train_test_split
from app.preprocessing.engine.preprocessor import Preprocessor
from app.preprocessing.engine.pipeline_builder import PipelineBuilder
from app.ml.models.factory import get_model
from app.ml.evaluation import Evaluator
from app.database.connection import get_supabase

logger = logging.getLogger(__name__)


class Trainer:
    def __init__(
        self,
        preprocessing_config : dict,
        algorithm : str,
        target : str,
        task : str | None = None,
        hyperparams : dict | None = None,
        test_size : float = 0.2,
        random_state : int = 42,
        scaling : bool = False
    ):
        """Store only values. Do not perform heavy operations here.
        Initialize `self.preprocessor`, `self.model`, and `self.matrix` 
        to `None` (they will be populated after training)."""

        self.preprocessor_config = preprocessing_config
        self.algorithm = algorithm
        self.target = target
        self.task = task
        self.hyperparams = hyperparams
        self.test_size = test_size
        self.random_state = random_state
        self.scaling = scaling

        self.preprocessor = None
        self.model = None
        self.matrix = None
        self.score = None

    def train(self, df: pd.DataFrame) -> dict:
        self._validate_data(df)
        if self.task is None:
            self.task = self._infer_task(df[self.target])

        X_train, X_test, y_train, y_test = self._split_train_test(df)

        # Always preprocess: imputation, encoding and scaling come from the column config.
        # Fit on train only, transform on test (prevents data leakage).
        self.preprocessor = Preprocessor(self.preprocessor_config)
        X_train_t = self.preprocessor.fit_transform(X_train)
        X_test_t = self.preprocessor.transform(X_test)

        self.model = get_model(
            model=self.algorithm, task_type=self.task, params=self.hyperparams
        )
        self.model.fit(X_train_t, y_train)

        self.matrix = Evaluator(self.task).evaluate(
            self.model, X_train_t, y_train, X_test_t, y_test
        )

        return {
            "task": self.task,
            "metrics": self.matrix,
            "n_train": len(X_train),
            "n_test": len(X_test),
        }


    def _split_train_test(self, df):
        features = [c["name"] for c in self.preprocessor_config["columns"]]
        X = df[features]
        y = df[self.target]
        # sklearn returns X_train, X_test, y_train, y_test (in this order)
        return train_test_split(
            X, y, test_size=self.test_size, random_state=self.random_state
        )


    def _infer_task(self, y: pd.Series) -> str:
        # Non-numeric or few-valued integer target means classification
        if not pd.api.types.is_numeric_dtype(y):
            return "classification"
        if pd.api.types.is_integer_dtype(y) and y.nunique() <= 10:
            return "classification"
        return "regression"


    def save(self, path: str) -> None:
        joblib.dump(
            {
                "preprocessor": self.preprocessor.pipeline,
                "model": self.model,
                "features": [c["name"] for c in self.preprocessor_config["columns"]],
                "target": self.target,
                "task": self.task,
                "algorithm": self.algorithm,
            },
            path,
        )

        logger.info("Model save successfully.")

    def _validate_data(self, df: pd.DataFrame) -> None:
        # Fail early with a clear message instead of a cryptic error later
        if df is None:
            raise ValueError(
                "Training data is None. Check the data loading step."
            )

        if df.empty:
            raise ValueError("Training dataset is empty.")

        if self.target not in df.columns:
            raise ValueError(
                f"Target column '{self.target}' not found. "
                f"Available columns: {list(df.columns)}"
            )