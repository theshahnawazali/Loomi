from enum import Enum

class ImputeStrategy(str, Enum):
    """Define the available strategies for handling missing values."""
    NONE = "none"
    MEAN = "mean"
    MEDIAN = "median"
    MOST_FREQUENT = "most_frequent"
    CONSTANT = "constant"


class EncodeStrategy(str, Enum):
    """Define the available strategies for encoding values values."""
    NONE = "none"
    ONEHOT = "onehot"
    ORDINAL = "ordinal"
    TARGET = "target"
    FREQUENCY = "frequency"
    BINARY = "binary"