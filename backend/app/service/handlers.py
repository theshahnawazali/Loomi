from app.enum.table_enums import ImputeStrategy,EncodeStrategy
from app.preprocessing.strategies.imputation import *
from app.preprocessing.strategies.encoding import *
from app.preprocessing.strategies.scaling import *

class ColumnHandlers:
    def __init__(self, col):
        self.column = col

    def build_imputer(self):
        """The imputer step is created from the column configuration: 
        ("imputer", SimpleImputer(...)). 
        If imputation is not set, it returns None.
        """
        strategy = self.column["user_impute_strategy"]
        strategy = getattr(strategy, "value", strategy)

        if strategy in (None, "none"):
            return None 

        factory = IMPUTATION_STRATEGIES.get(strategy)

        if factory is None:
            raise Exception(f"Unknown imputation: {strategy}")
            # raise InvalidConfigError(f"Unknown imputation: {strategy}")
        return ("imputer", factory())


    def build_encoder(self):
        """The encoder step is created from the column configuration: 
        ("encoder", SimpleEncoder(...)). 
        If encoder is not set, it returns None.
        """
        strategy = self.column["user_encode_strategy"]
        # Accept both an enum member (ENCODING_STRATEGIES.NONE) and a plain string ("none")
        strategy = getattr(strategy, "value", strategy)

        # "none" means: no encoding step for this column
        if strategy in (None, "none"):
            return None

        factory = ENCODING_STRATEGIES.get(strategy)
        if factory is None:
            raise Exception(f"Unknown encoding: {strategy}")

        return ("encoder", factory())

    def build_scaler(self):
        """
        """
        # strategy = self.column["user_scale_strategy"]
        # strategy = getattr(strategy, "value", strategy)

        # if strategy in (None, "none"):
        #     return None

        # facotry = SCALING_STRATEGIES.get(strategy)
        # if facotry is None:
        #     raise Exception(f"Unknown scaling: {strategy}")

        # return ("scaler", facotry())