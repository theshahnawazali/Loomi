from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import *

class ModelService:
    def __init__(self, db : Session):
        self.db = db

    def get_model_scores(
        self,
        dataset_id : UUID,
        model_unique_name : UUID
    ) -> dict:
        data = self.db.scalar(
            select(Models).where(
                Models.dataset_id == dataset_id and Models.unique_name == model_unique_name
            )
        )

        if not data:
            return {
                "message" : "No data found",
            }
        
        return {
            "message" : "Data fetch successful",
            "scores" : data.scores
        }

    def change_model_name(
        self,
        dataset_id : UUID,
        unique_id : UUID,
        name : str
    ):
        try:
            data = self.db.scalar(
                select(Models).where(
                    Models.dataset_id == dataset_id and Models.unique_name == unique_id
                )
            )

            if not data:
                return {
                    "message" : "No data found",
                }

            data.model_name = name

            self.db.commit()

            return {
                "message" : "Model name change successfull"
            }

        except Exception as e:
            self.db.rollback()
            return {
                "message" : "unable to set model name",
            }

    def new_pridiction(self):
        pass