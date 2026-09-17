from .auth import router as auth_router
from .projects import router as project_router
from .datasets import router as dataset_router

routers = [
    auth_router,
    project_router,
    dataset_router
]