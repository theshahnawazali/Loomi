import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from supabase import acreate_client

load_dotenv()

DATABASE_URL = os.getenv("SUPABASE_URL")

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
