from app.enum.table_enums import ImputeStrategy,EncodeStrategy
from app.preprocessing.strategies.imputation import *
from app.preprocessing.strategies.encoding import *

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
        """

        """
        strategy = self.column["user_encode_strategy"]
        # Accept both an enum member (ImputeStrategy.NONE) and a plain string ("none")
        strategy = getattr(strategy, "value", strategy)

        # "none" means: no imputation step for this column
        if strategy in (None, "none"):
            return None

        factory = ENCODING_STRATEGIES.get(strategy)
        if factory is None:
            raise Exception(f"Unknown encoding: {strategy}")

        return ("encoder", factory())

    def build_scaler(self):
        """

        """
        pass