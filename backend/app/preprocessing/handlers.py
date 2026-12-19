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

        if strategy is ImputeStrategy.NONE:
            return None 

        factory = IMPUTATION_STRATEGIES.get(strategy)

        if factory is None:
            raise Exception(f"Unknown imputation: {strategy}")
            # raise InvalidConfigError(f"Unknown imputation: {strategy}")
        return ("imputer", factory(self.column.fill_value))


    def build_encoder(self):
        """

        """
        strategy = self.column["user_encode_strategy"]

        if strategy is EncodeStrategy.NONE:
            return None

        factory = ENCODING_STRATEGIES.get(strategy)
        if factory is None:
            raise Exception(f"Unknown encoding: {strategy}")

        return ("encoder", factory(self.column.fill_value))

    def build_scaler(self):
        """

        """
        pass