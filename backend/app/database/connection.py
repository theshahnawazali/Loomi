import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from supabase import acreate_client

load_dotenv()

DATABASE_URL = os.getenv("SUPABASE_URL")

# Create the database engine.
engine = create_engine(DATABASE_URL, echo=False)

# Configure the database sessions factory.
SessionLocal = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)

async def get_supabase():
    """Create and return Supabase client."""
    supabase = await acreate_client(
        os.getenv("PROJECT_URL"),
        os.getenv("SUPABASE_KEY")
    )
    return supabase
