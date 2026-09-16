from .auth import router as auth_router
from .projects import router as project_router

routers = [
    auth_router,
    project_router
]