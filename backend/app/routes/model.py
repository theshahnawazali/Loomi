from uuid import UUID

from fastapi import APIRouter,Depends, Request
from ..schemas.model import ChangeModelName, NewPrediction
from ..service.model import ModelService
from ..database.dependancies import get_db
from ..core.dependancies import get_current_user
from ..core.limiter import limiter

from app.service.storage import StorageService
from app.core.dependancies import get_storage
from sqlalchemy.orm import Session


router = APIRouter(tags=["Models"])

@router.get("/model/{dataset_id}")
@limiter.limit("5/minute")
def get_user_all_models(
    request : Request,
    dataset_id : UUID,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    service = ModelService(db=db)

    return service.get_all_model(
        dataset_id=dataset_id
    )

@router.get("/model/score/{dataset_id}/{unique_id}")
@limiter.limit("5/minute")
def get_model_scores(
    request : Request,
    dataset_id : UUID,
    unique_id : UUID,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
) -> dict:
    service = ModelService(db=db)

    return service.get_model_scores(
        dataset_id=dataset_id,
        model_unique_name=unique_id
    )

@router.post("/model/change-name")
@limiter.limit("5/minute")
def change_model_name(
    request : Request,
    body : ChangeModelName,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    service = ModelService(db=db)

    return service.change_model_name(
        dataset_id=body.dataset_id,
        unique_id=body.unique_id,
        name=body.name
    )

@router.post("/model/pridict")
@limiter.limit("5/minute")
async def make_new_prediction(
    request : Request,
    body : NewPrediction,
    db : Session = Depends(get_db),
    authorization = Depends(get_current_user)
):
    storage = await StorageService.create()
    path = f"{body.dataset_id}/{body.unique_id}.pkl"
    model = await storage.load_model(
        path=path
    )
    service = ModelService(db=db)

    return service.new_pridiction(
        input_data=body.input_data,
        model=model
    )