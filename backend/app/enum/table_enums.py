from enum import Enum

class ImputeStrategy(str, Enum):
    NONE = "none"
    MEAN = "mean"
    MEDIAN = "median"
    MOST_FREQUENT = "most_frequent"
    CONSTANT = "constant"


class EncodeStrategy(str, Enum):
    NONE = "none"
    ONEHOT = "onehot"
    ORDINAL = "ordinal"
    TARGET = "target"
    FREQUENCY = "frequency"
    BINARY = "binary"