from typing import Literal
from pydantic import BaseModel

class BaseModelConfig(BaseModel):
    pass

class LinearRegressionConfig(BaseModelConfig):
    fit_intercept : bool = True
    copy_X : bool = True
    positive : bool = False

class LogisticRegrassionConfig(BaseModelConfig):
    penalty: Literal["l1", "l2", "elasticnet", None] = "l2"
    C: float = 1.0
    fit_intercept: bool = True
    random_state: int | None = None
    solver: Literal[
        "lbfgs",
        "liblinear",
        "newton-cg",
        "newton-cholesky",
        "sag",
        "saga",
    ] = "lbfgs"
    max_iter: int = 100

class RandomForestConfig(BaseModelConfig):
    n_estimators: int = 100
    max_depth: int | None = None
    min_samples_split: int | float = 2
    min_samples_leaf: int | float = 1
    bootstrap: bool = True
    random_state: int | None = None
    n_jobs: int | None = None
    verbose: int = 0

class SVMConfig(BaseModelConfig):
    C: float = 1.0
    kernel: Literal[
        "linear",
        "poly",
        "rbf",
        "sigmoid"
    ] = "rbf"

    degree: int = 3
    gamma: str | float = "scale"
    coef0: float = 0.0
    shrinking: bool = True
    probability: bool = False
    tol: float = 1e-3
    cache_size: float = 200
    class_weight: dict | Literal["balanced"] | None = None
    verbose: bool = False
    max_iter: int = -1
    random_state: int | None = None