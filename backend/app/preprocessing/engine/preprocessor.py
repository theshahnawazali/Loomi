import io
import pandas as pd
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.models import *
from app.database.connection import get_supabase
from sklearn.preprocessing import StandardScaler
from app.ml.models.factory import get_model
from app.preprocessing.engine.pipeline_builder import PipelineBuilder

from sklearn.pipeline import Pipeline

class Preprocessor:
    def __init__(
        self,
        config : dict
    ):
        """validate(config) -> PipelineBuilder(config).build() -> Store in self.pipeline."""
        self.config = config
        self.pipeline = PipelineBuilder(config=config).build()
        self.scaler = StandardScaler()

        self.trained_model = None


    def fit(
        self,
        X,
        y,
        task,
        algorithm
    ):
        model = Pipeline([
            ("preprocessor" , self.pipeline),
            (task,algorithm)
        ])

        model.fit(X=X, y=y)

        self.trained_model = model

    def fit_transform(self, X):
        return self.scaler.fit_transform(X=X)

    def transform(self, X):
        return self.scaler.transform(X=X)

    def save(self, Path : str) -> None:
        pass

    @classmethod
    def load(cls, Path : str) -> "Preprocessor":
        pass

    def _clean(self ,X):
        pass

