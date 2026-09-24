from enum import Enum

class ProblemType(str, Enum):
    REGRATION = "regresstion"
    CLASSIFICATION = "classification"

class Algorithms(str, Enum):
    LINEAR = "linear"
    KNN = "knn"
    SVM = "svm"
    DECISION_TREE = "decision_tree"