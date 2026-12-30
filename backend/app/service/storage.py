import io
import joblib
import pandas as pd
from app.models import *
from sqlalchemy import select
from app.database.connection import get_supabase, get_db, worker_client, close_worker_client

class StorageService:
    DATASET_BUCKET = "datasets"
    MODEL_BUCKET = "models"


    def __init__(self, client):
        self.client = client 


    @classmethod
    async def create(cls) -> "StorageService": # type: ignore
        client = await get_supabase()
        return cls(client)

    @classmethod
    async def create_for_worker(cls) -> "StorageService":
        client = await worker_client()
        return cls(client)

    async def close(self) -> None:
        await close_worker_client(client=self.client)


    async def upload_model(self, local_path: str, remote_path: str) -> str:
    # Read the saved file as raw bytes. No need to joblib.load it.
        with open(local_path, "rb") as f:
            data = f.read()

        await self.client.storage.from_(self.MODEL_BUCKET).upload(
            path=remote_path,
            file=data,
            file_options={"content-type": "application/octet-stream", "upsert": "true"},
        )
        return remote_path
    
    async def load_model(
        self,
        path : str
    ):
        response = await self.client.storage.from_(self.MODEL_BUCKET).download(
            path
        )
        
        model = joblib.load(io.BytesIO(response))

        return model

    async def delete_model(
        self,
    ):
        pass

    async def upload_dataset(
        self,
        path,
        file,
        file_options = dict
    ):
        responce = await self.client.storage.from_(self.DATASET_BUCKET).upload(
            path=path,
            file=file,
            file_options=file_options
        )

        return responce

    async def load_dataset(
        self,
        dataset_id : int
    ):
        try:
            db = get_db()

            data = db.scalar(
                select(Datasets).where(Datasets.id == dataset_id)
            )

            if not data:
                return None

            path = data.file_path

            file_bytes = await self.client.storage.from_(self.DATASET_BUCKET).download(
                path=path
            )

            return pd.read_csv(io.BytesIO(file_bytes))
        finally:
            db.close()


    async def delete_dataset(
        self,
    ):
        pass