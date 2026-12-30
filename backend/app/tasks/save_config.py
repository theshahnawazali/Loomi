from uuid import UUID

from app.database.celery_app import celery
from app.core.logger import get_logger
from app.database.connection import get_db, close_db
from app.models import *

from sqlalchemy import select

logger = get_logger(__name__)


@celery.task(bind=True)
def save_configurations(
    self,
    config : dict,
    dataset_id : UUID
):
    db = get_db()
    try:
        data = db.scalars(
            select(DatasetConfigSchema).where(DatasetConfigSchema.dataset_id == dataset_id)
        ).all()

        if not data:
            logger.info(f"No dataset found with dataset id : {dataset_id}")
            return

    # for i in data:
    #     logger.info(i["user_impute_strategy"])
    finally:
        close_db()