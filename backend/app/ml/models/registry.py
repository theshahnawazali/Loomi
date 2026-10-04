from sklearn.linear_model import (
    LinearRegression,
    LogisticRegression,
)
from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.svm import (
    SVC,
    SVR,
)


MODEL_REGISTRY = {
    "linear": {
        "regression": LinearRegression,
        "classification": LogisticRegression,
    },
    "random-forest": {
        "regression": RandomForestRegressor,
        "classification": RandomForestClassifier,
    },
    "svm": {
        "regression": SVR,
        "classification": SVC,
    },
}