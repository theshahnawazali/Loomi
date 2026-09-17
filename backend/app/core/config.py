import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = "68258tcotoq711dboaw79u4" 
ALGORITHM = "HS256"

OPEN_PATHS = ["/auth/login", "/auth/signup", "/docs", "/openapi.json", "/redoc", "/health"]

POSTGRES_ADMIN = os.getenv("POSTGRES_ADMIN")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
DB = os.getenv("POSTGRES_DB")