import numpy as np
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    r2_score,
)


class Evaluator:
    def __init__(self, task: str):
        if task not in ("regression", "classification"):
            raise ValueError(f"Unknown task: {task}")
        self.task = task

    def evaluate(self, model, X_train, y_train, X_test, y_test) -> dict:
        """Train aur test dono pe score. Return: {"train": {...}, "test": {...}}"""
        return {
            "train": self.score(y_train, model.predict(X_train)),
            "test":  self.score(y_test,  model.predict(X_test)),
        }

    def score(self, y_true, y_pred) -> dict:
        if self.task == "regression":
            return self._regression(y_true, y_pred)
        return self._classification(y_true, y_pred)

    def _regression(self, y_true, y_pred) -> dict:
        return {
            "r2": float(r2_score(y_true, y_pred)),
            "mae": float(mean_absolute_error(y_true, y_pred)),
            "rmse": float(np.sqrt(mean_squared_error(y_true, y_pred))),
        }

    def _classification(self, y_true, y_pred) -> dict:
        return {
            "accuracy": float(accuracy_score(y_true, y_pred)),
            "f1_weighted": float(f1_score(y_true, y_pred, average="weighted")),
        }