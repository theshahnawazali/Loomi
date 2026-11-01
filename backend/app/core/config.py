import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY") 
ALGORITHM = os.getenv("ALGORITHM")
BACKEND_URL = os.getenv("BACKEND_URL")

OPEN_PATHS = ["/auth/login", "/auth/signup", "/docs", "/openapi.json", "/redoc", "/health"]


origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    BACKEND_URL,
]