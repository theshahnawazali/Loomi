from sklearn.linear_model import (
    LinearRegression,
    LogisticRegression,
    LogisticRegressionCV,
    Ridge,
    RidgeClassifier,
    RidgeCV,
    RidgeClassifierCV,
    Lasso,
    LassoCV,
    ElasticNet,
    ElasticNetCV
)
from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor,
)
from sklearn.svm import (
    SVC,
    SVR,
)

from sklearn.tree import (
    DecisionTreeClassifier,
    DecisionTreeRegressor
)

from sklearn.ensemble import (
    RandomForestClassifier,
    RandomForestRegressor,
    GradientBoostingClassifier,
    GradientBoostingRegressor
)

from sklearn.neighbors import (
    KNeighborsRegressor,
    KNeighborsClassifier,
)

from sklearn.naive_bayes import GaussianNB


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
    "ridge" : {
        "regression" : Ridge,
        "classification" : RidgeClassifier
    },
    "ridge-cv" : {
        "regression" : RidgeCV,
        "classification" : RidgeClassifierCV
    },
    "lasso" : {
        "regression" : Lasso
    },
    "lasso-cv" : {
        "regression" : LassoCV
    },
    "elastic-net" : {
        "regression" : ElasticNet
    },
    "elastic-net-cv" : {
        "regression" : ElasticNetCV
    },
    "logistic": {
        "classification": LogisticRegression,
    },

    "logistic-cv": {
        "classification": LogisticRegressionCV,
    },

    "decision-tree": {
        "regression": DecisionTreeRegressor,
        "classification": DecisionTreeClassifier,
    },

    "gradient-boosting": {
        "regression": GradientBoostingRegressor,
        "classification": GradientBoostingClassifier,
    },

    "knn": {
        "regression": KNeighborsRegressor,
        "classification": KNeighborsClassifier,
    },

    "naive-bayes": {
        "classification": GaussianNB,
    },
    
}