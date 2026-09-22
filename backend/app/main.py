from fastapi import FastAPI
from app.models import *
from app.database.connection import engine
from app.database.base import Base
from app.exceptions.exception import AppExceptions
from app.exceptions.handler import input_filed_empty_handler
from app.routes import *
from contextlib import asynccontextmanager
from app.database.buckets import ensure_buckets

@asynccontextmanager
async def lifespan(app: FastAPI):
    await ensure_buckets()

    yield


app = FastAPI(lifespan=lifespan)

Base.metadata.create_all(engine)

for router in routers:
    app.include_router(router)

app.add_exception_handler(
    AppExceptions,
    input_filed_empty_handler,
)

@app.get("/health")
def check_health():
    return {
        "status" : True
    }

@app.get("/")
def root():
    return {
        "status" : True
    }