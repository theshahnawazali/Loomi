import os
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = "68258tcotoq711dboaw79u4" 
ALGORITHM = "HS256"

OPEN_PATHS = ["/auth/login", "/auth/signup", "/docs", "/openapi.json", "/redoc", "/health"]
