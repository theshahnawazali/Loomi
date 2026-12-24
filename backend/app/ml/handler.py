import io
import pandas as pd
from app.models import *
from sqlalchemy import select
from app.database.connection import get_supabase, get_db, close_db



async def load_dataset(dataset_id : int):
    """Load dataset into csv and return"""
    try:
        db = get_db()

        data = db.scalar(
            select(Datasets).where(Datasets.id == dataset_id)
        )

        if data:
            path = data.file_path
            supabase = await get_supabase()

            file_bytes = await supabase.storage.from_("datasets").download(path=path)

            df = pd.read_csv(io.BytesIO(file_bytes))

            return df

        else:
            return None


    finally:
        db.close()