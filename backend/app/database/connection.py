import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from supabase import acreate_client
from app.core.config import POSTGRES_ADMIN,POSTGRES_PASSWORD,DB

load_dotenv()

DATABASE_URL = f"postgresql+psycopg://{POSTGRES_ADMIN}:{POSTGRES_PASSWORD}@postgres:5432/{DB}"

engine = create_engine(DATABASE_URL, echo=False)

SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

async def get_supabase():
    supabase = await acreate_client(
        os.getenv("PROJECT_URL"),
        os.getenv("SUPABASE_KEY")
    )
    return supabase
