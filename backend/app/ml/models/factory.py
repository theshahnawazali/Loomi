from app.ml.models.registry import MODEL_REGISTRY
from app.ml.models.config import MODEL_CONFIGS


def get_model(
    model: str,
    task_type: str,
    params: dict | None = None,
):
    params = params or {}

    # Check model
    if model not in MODEL_REGISTRY:
        raise ValueError(f"Unsupported model: {model}")

    # Check task
    if task_type not in MODEL_REGISTRY[model]:
        raise ValueError(f"Unsupported task: {task_type}")

    # Get config class
    config_cls = MODEL_CONFIGS[model][task_type]

    # Validate params
    validated_params = config_cls(
        **params
    ).model_dump(exclude_none=True)

    # Get sklearn class
    estimator_cls = MODEL_REGISTRY[model][task_type]

    # Return estimator
    return estimator_cls(**validated_params)