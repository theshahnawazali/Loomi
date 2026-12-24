from typing import Literal
from pydantic import BaseModel, ConfigDict


# ============================================================
# BASE
# ============================================================

class BaseModelConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")


# ============================================================
# LINEAR REGRESSION
# ============================================================

class LinearRegressionConfig(BaseModelConfig):
    fit_intercept: bool = True
    copy_X: bool = True
    positive: bool = False
    n_jobs: int | None = None


class RidgeConfig(BaseModelConfig):
    alpha: float = 1.0
    fit_intercept: bool = True
    copy_X: bool = True
    max_iter: int | None = None
    tol: float = 1e-4
    solver: Literal[
        "auto", "svd", "cholesky", "lsqr",
        "sparse_cg", "sag", "saga", "lbfgs"
    ] = "auto"
    positive: bool = False
    random_state: int | None = None


class RidgeCVConfig(BaseModelConfig):
    alphas: list[float] | None = None
    fit_intercept: bool = True
    scoring: str | None = None
    cv: int | None = None
    gcv_mode: Literal["auto", "svd", "eigen"] | None = None
    alpha_per_target: bool = False


class RidgeClassifierConfig(BaseModelConfig):
    alpha: float = 1.0
    fit_intercept: bool = True
    copy_X: bool = True
    max_iter: int | None = None
    tol: float = 1e-4
    class_weight: dict | Literal["balanced"] | None = None
    solver: Literal[
        "auto", "svd", "cholesky", "lsqr",
        "sparse_cg", "sag", "saga", "lbfgs"
    ] = "auto"
    positive: bool = False
    random_state: int | None = None


class RidgeClassifierCVConfig(BaseModelConfig):
    alphas: list[float] | None = None
    fit_intercept: bool = True
    scoring: str | None = None
    cv: int | None = None
    class_weight: dict | Literal["balanced"] | None = None


class LassoConfig(BaseModelConfig):
    alpha: float = 1.0
    fit_intercept: bool = True
    precompute: bool = False
    max_iter: int = 1000
    tol: float = 1e-4
    warm_start: bool = False
    positive: bool = False
    random_state: int | None = None
    selection: Literal["cyclic", "random"] = "cyclic"


class LassoCVConfig(BaseModelConfig):
    eps: float = 1e-3
    alphas: int | list[float] | None = None
    fit_intercept: bool = True
    max_iter: int = 1000
    tol: float = 1e-4
    cv: int | None = None
    n_jobs: int | None = None
    random_state: int | None = None
    selection: Literal["cyclic", "random"] = "cyclic"


class ElasticNetConfig(BaseModelConfig):
    alpha: float = 1.0
    l1_ratio: float = 0.5
    fit_intercept: bool = True
    max_iter: int = 1000
    tol: float = 1e-4
    positive: bool = False
    random_state: int | None = None
    selection: Literal["cyclic", "random"] = "cyclic"


class ElasticNetCVConfig(BaseModelConfig):
    l1_ratio: float | list[float] = 0.5
    eps: float = 1e-3
    alphas: int | list[float] | None = None
    fit_intercept: bool = True
    max_iter: int = 1000
    tol: float = 1e-4
    cv: int | None = None
    n_jobs: int | None = None
    random_state: int | None = None

# ============================================================
# LOGISTIC REGRESSION
# ============================================================

class LogisticRegressionConfig(BaseModelConfig):
    penalty: Literal["l1", "l2", "elasticnet", None] = "l2"
    C: float = 1.0
    fit_intercept: bool = True
    random_state: int | None = None
    solver: Literal[
        "lbfgs", "liblinear", "newton-cg",
        "newton-cholesky", "sag", "saga"
    ] = "lbfgs"
    max_iter: int = 100
    class_weight: dict | Literal["balanced"] | None = None
    l1_ratio: float | None = None
    n_jobs: int | None = None


class LogisticRegressionCVConfig(BaseModelConfig):
    Cs: int | list[float] = 10
    fit_intercept: bool = True
    cv: int | None = None
    penalty: Literal["l1", "l2", "elasticnet"] = "l2"
    scoring: str | None = None
    solver: Literal[
        "lbfgs", "liblinear", "newton-cg",
        "newton-cholesky", "sag", "saga"
    ] = "lbfgs"
    max_iter: int = 100
    class_weight: dict | Literal["balanced"] | None = None
    random_state: int | None = None
    n_jobs: int | None = None
    l1_ratios: list[float] | None = None


# ============================================================
# DECISION TREE
# ============================================================

class DecisionTreeRegressorConfig(BaseModelConfig):
    criterion: Literal[
        "squared_error", "friedman_mse",
        "absolute_error", "poisson"
    ] = "squared_error"
    splitter: Literal["best", "random"] = "best"
    max_depth: int | None = None
    min_samples_split: int | float = 2
    min_samples_leaf: int | float = 1
    max_features: int | float | Literal["sqrt", "log2"] | None = None
    random_state: int | None = None
    max_leaf_nodes: int | None = None
    ccp_alpha: float = 0.0


class DecisionTreeClassifierConfig(BaseModelConfig):
    criterion: Literal["gini", "entropy", "log_loss"] = "gini"
    splitter: Literal["best", "random"] = "best"
    max_depth: int | None = None
    min_samples_split: int | float = 2
    min_samples_leaf: int | float = 1
    max_features: int | float | Literal["sqrt", "log2"] | None = None
    random_state: int | None = None
    class_weight: dict | Literal["balanced"] | None = None
    max_leaf_nodes: int | None = None
    ccp_alpha: float = 0.0


# ============================================================
# RANDOM FOREST
# ============================================================

class _RandomForestBase(BaseModelConfig):
    n_estimators: int = 100
    max_depth: int | None = None
    min_samples_split: int | float = 2
    min_samples_leaf: int | float = 1
    max_features: int | float | Literal["sqrt", "log2"] | None = None
    bootstrap: bool = True
    random_state: int | None = None
    n_jobs: int | None = None
    verbose: int = 0
    max_leaf_nodes: int | None = None
    ccp_alpha: float = 0.0


class RandomForestRegressorConfig(_RandomForestBase):
    criterion: Literal[
        "squared_error", "absolute_error",
        "friedman_mse", "poisson"
    ] = "squared_error"


class RandomForestClassifierConfig(_RandomForestBase):
    criterion: Literal["gini", "entropy", "log_loss"] = "gini"
    class_weight: dict | Literal[
        "balanced", "balanced_subsample"
    ] | None = None



# ============================================================
# GRADIENT BOOSTING
# ============================================================

class GradientBoostingRegressorConfig(BaseModelConfig):
    loss: Literal["squared_error", "absolute_error", "huber", "quantile"] = "squared_error"
    learning_rate: float = 0.1
    n_estimators: int = 100
    subsample: float = 1.0
    criterion: Literal["friedman_mse", "squared_error"] = "friedman_mse"
    min_samples_split: int | float = 2
    min_samples_leaf: int | float = 1
    max_depth: int = 3
    max_features: int | float | Literal["sqrt", "log2"] | None = None
    random_state: int | None = None
    alpha: float = 0.9


class GradientBoostingClassifierConfig(BaseModelConfig):
    loss: Literal["log_loss", "exponential"] = "log_loss"
    learning_rate: float = 0.1
    n_estimators: int = 100
    subsample: float = 1.0
    criterion: Literal["friedman_mse", "squared_error"] = "friedman_mse"
    min_samples_split: int | float = 2
    min_samples_leaf: int | float = 1
    max_depth: int = 3
    max_features: int | float | Literal["sqrt", "log2"] | None = None
    random_state: int | None = None


# ============================================================
# SVM
# ============================================================

class _SVMBase(BaseModelConfig):
    C: float = 1.0
    kernel: Literal["linear", "poly", "rbf", "sigmoid"] = "rbf"
    degree: int = 3
    gamma: Literal["scale", "auto"] | float = "scale"
    coef0: float = 0.0
    shrinking: bool = True
    tol: float = 1e-3
    cache_size: float = 200
    verbose: bool = False
    max_iter: int = -1


class SVRConfig(_SVMBase):
    epsilon: float = 0.1


class SVCConfig(_SVMBase):
    probability: bool = False
    class_weight: dict | Literal["balanced"] | None = None
    random_state: int | None = None

# ============================================================
# K NEAREST NEIGHBORS
# ============================================================

class KNeighborsRegressorConfig(BaseModelConfig):
    n_neighbors: int = 5
    weights: Literal["uniform", "distance"] = "uniform"
    algorithm: Literal["auto", "ball_tree", "kd_tree", "brute"] = "auto"
    leaf_size: int = 30
    p: float = 2
    n_jobs: int | None = None


class KNeighborsClassifierConfig(KNeighborsRegressorConfig):
    pass


# ============================================================
# NAIVE BAYES
# ============================================================

class GaussianNBConfig(BaseModelConfig):
    priors: list[float] | None = None
    var_smoothing: float = 1e-9





# ============================================================
# REGISTRY
# ============================================================

MODEL_CONFIGS = {

    "linear": {
        "regression": LinearRegressionConfig,
        "classification": LogisticRegressionConfig,
    },

    "ridge": {
        "regression": RidgeConfig,
        "classification": RidgeClassifierConfig,
    },

    "ridge-cv": {
        "regression": RidgeCVConfig,
        "classification": RidgeClassifierCVConfig,
    },

    "lasso": {
        "regression": LassoConfig,
    },

    "lasso-cv": {
        "regression": LassoCVConfig,
    },

    "elastic-net": {
        "regression": ElasticNetConfig,
    },

    "elastic-net-cv": {
        "regression": ElasticNetCVConfig,
    },

    "logistic": {
        "classification": LogisticRegressionConfig,
    },

    "logistic-cv": {
        "classification": LogisticRegressionCVConfig,
    },

    "decision-tree": {
        "regression": DecisionTreeRegressorConfig,
        "classification": DecisionTreeClassifierConfig,
    },

    "random-forest": {
        "regression": RandomForestRegressorConfig,
        "classification": RandomForestClassifierConfig,
    },

    "gradient-boosting": {
        "regression": GradientBoostingRegressorConfig,
        "classification": GradientBoostingClassifierConfig,
    },

    "svm": {
        "regression": SVRConfig,
        "classification": SVCConfig,
    },

    "knn": {
        "regression": KNeighborsRegressorConfig,
        "classification": KNeighborsClassifierConfig,
    },

    "naive-bayes": {
        "classification": GaussianNBConfig,
    },
}