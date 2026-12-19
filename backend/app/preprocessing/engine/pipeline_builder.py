from ..handlers import ColumnHandlers
from sklearn.compose import ColumnTransformer
from app.database.connection import get_db, close_db
from app.models import *
from sqlalchemy import select
from sklearn.pipeline import Pipeline

class PipelineBuilder:
    def __init__(self, config):
        self.config = config

    

    def build(self) -> ColumnTransformer:
        """Public method. Call `_build_column_pipeline` for each column,
        then combine them all into a `ColumnTransformer` and return it.
        """
        transformers = []

        for col in self.config['columns']:
            pipeline = self._build_column_pipeline(col)

            if pipeline is not None:
                transformers.append((
                        col,
                        pipeline,
                        [col]
                    ))

                
        return ColumnTransformer(
            transformers=transformers,
            remainder='drop'
        )


    def _build_column_pipeline(self, column):
        """Steps for a column: Imputer -> Encoder -> Scaler (in this order).
        If there are no steps, return "passthrough".
        """
        steps = []
        imputer = ColumnHandlers(column).build_imputer()
        encoder = ColumnHandlers(column).build_encoder()


        if imputer is not None:
            steps.append(imputer)

        if encoder is not None:
            steps.append(encoder)

        if not steps:
            return None
        else:
            return Pipeline(steps=steps)

        
        # print(column)

    def _collect_steps(self):
        """Call the three handlers (build_imputer, build_encoder, build_scaler)
        and filter out those that return None."""
        pass

