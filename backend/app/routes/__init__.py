from .auth import router as auth_router
from .projects import router as project_router
from .datasets import router as dataset_router
from .training import router as training_router
from .model import router as model_router

routers = [
    auth_router,
    project_router,
    dataset_router,
    training_router,
    model_router
]