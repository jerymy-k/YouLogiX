from fastapi import APIRouter, Depends, status

from app.modules.colis.schemas import ColisCreate, ColisResponse
from app.modules.colis.service import ColisService, get_colis_service

router = APIRouter(prefix="/colis", tags=["Colis"])


@router.post("", response_model=ColisResponse, status_code=status.HTTP_201_CREATED,
             summary="Créer un colis")
def create_colis(data: ColisCreate, service: ColisService = Depends(get_colis_service)) -> ColisResponse:
    return service.create(data)


@router.get("/{colis_id}", response_model=ColisResponse, summary="Détail d'un colis")
def get_colis(colis_id: int, service: ColisService = Depends(get_colis_service)) -> ColisResponse:
    return service.get(colis_id)