from fastapi import APIRouter, Depends, status

from app.core.pagination import Page, PaginationParams
from app.modules.colis.schemas import ColisCreate, ColisFilters, ColisResponse
from app.modules.colis.service import ColisService, get_colis_service
from app.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisFilters,
    ColisResponse,
    ColisUpdate,
)
from app.modules.colis.schemas import (
    ColisAssign,
    ColisCreate,
    ColisFilters,
    ColisResponse,
    ColisStatutUpdate,
    ColisUpdate,
)

router = APIRouter(prefix="/colis", tags=["Colis"])


@router.post(
    "", response_model=ColisResponse, status_code=status.HTTP_201_CREATED, summary="Créer un colis"
)
def create_colis(
    data: ColisCreate, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.create(data)


@router.get("/{colis_id}", response_model=ColisResponse, summary="Détail d'un colis")
def get_colis(colis_id: int, service: ColisService = Depends(get_colis_service)) -> ColisResponse:
    return service.get(colis_id)


@router.get("", response_model=Page[ColisResponse], summary="Lister et filtrer les colis")
def list_colis(
    params: PaginationParams = Depends(),
    filters: ColisFilters = Depends(),
    service: ColisService = Depends(get_colis_service),
) -> Page[ColisResponse]:
    return service.list(params, filters)


from app.modules.colis.schemas import ColisCreate, ColisFilters, ColisResponse, ColisUpdate


@router.patch("/{colis_id}", response_model=ColisResponse, summary="Modifier un colis")
def update_colis(
    colis_id: int, data: ColisUpdate, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.update(colis_id, data)


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Supprimer un colis")
def delete_colis(colis_id: int, service: ColisService = Depends(get_colis_service)) -> None:
    service.delete(colis_id)


@router.patch(
    "/{colis_id}/assigner", response_model=ColisResponse, summary="Assigner un colis à un livreur"
)
def assign_colis(
    colis_id: int, data: ColisAssign, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.assign(colis_id, data)


@router.patch(
    "/{colis_id}/statut", response_model=ColisResponse, summary="Changer le statut d'un colis"
)
def change_statut_colis(
    colis_id: int, data: ColisStatutUpdate, service: ColisService = Depends(get_colis_service)
) -> ColisResponse:
    return service.change_statut(colis_id, data)
