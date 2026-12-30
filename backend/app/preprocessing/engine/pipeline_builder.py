from sqlalchemy import select
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer

from ...service.handlers import ColumnHandlers
from app.models import *
from app.core.logger import get_logger

logger = get_logger(__name__)

class PipelineBuilder:
    def __init__(self, config):
        self.config = config

    

    def build(self) -> ColumnTransformer:
        """Public method. Call `_build_column_pipeline` for each column,
        then combine them all into a `ColumnTransformer` and return it.
        """
        transformers = []

        for i, col in enumerate(self.config["columns"]):
            logger.info(
                "%s -> impute=%r encode=%r",
                col["name"], col["user_impute_strategy"], col["user_encode_strategy"],
            )
            
            col_name = col["name"]
            transformer = self._build_column_pipeline(col)

            # A column with no steps (for example Pclass with strategy "none") must still be
            # kept. "passthrough" sends it to the model unchanged, instead of dropping it.
            if transformer is None:
                transformer = "passthrough"

            # The transformer name must be unique, so use the index
            transformers.append((f"col_{i}", transformer, [col_name]))

        return ColumnTransformer(
            transformers=transformers,
            remainder="drop",
        )

    def _build_column_pipeline(self, column):
        """Steps for a column: Imputer -> Encoder -> Scaler (in this order).
        If there are no steps, return "passthrough".
        """
        steps = []
        imputer = ColumnHandlers(column).build_imputer()
        encoder = ColumnHandlers(column).build_encoder()
        scaler = None
        # scaler = ColumnHandlers(column).build_scaler()


        if imputer is not None:
            steps.append(imputer)

        if encoder is not None:
            steps.append(encoder)

        if scaler is not None:
            steps.append(scaler)

        transformer = Pipeline(steps) if steps else "passthrough"

        return transformer

    def _collect_steps(self):
        """Call the three handlers (build_imputer, build_encoder, build_scaler)
        and filter out those that return None."""
        pass

