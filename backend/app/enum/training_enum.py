from enum import Enum

class ProblemType(str, Enum):
    """Define the supported machine learning problem types."""
    REGRESSION = "regression"
    CLASSIFICATION = "classification"

class Algorithms(str, Enum):
    """Define all the available Machine leaning algoriths"""
    LINEAR = "linear"
    KNN = "knn"
    SVM = "svm"
    DECISION_TREE = "decision_tree"

class TrainingStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"
