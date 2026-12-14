import logging

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.db.session import get_db
from app.modules.client.repository import ClientRepository
from app.modules.colis.mapper import to_colis_model, to_colis_response
from app.modules.colis.models import Colis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import ColisCreate, ColisResponse
from app.modules.destinataire.repository import DestinataireRepository
from app.modules.historique.models import HistoriqueStatut
from app.modules.historique.repository import HistoriqueRepository
from app.modules.zone.repository import ZoneRepository
from app.core.pagination import Page, PaginationParams, build_page
from app.modules.colis.schemas import ColisFilters

logger = logging.getLogger(__name__)


class ColisService:
    def __init__(
        self,
        repository: ColisRepository,
        historique_repository: HistoriqueRepository,
        client_repository: ClientRepository,
        destinataire_repository: DestinataireRepository,
        zone_repository: ZoneRepository,
    ) -> None:
        self.repository = repository
        self.historique_repository = historique_repository
        self.client_repository = client_repository
        self.destinataire_repository = destinataire_repository
        self.zone_repository = zone_repository

    def _get_or_404(self, colis_id: int) -> Colis:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        return colis

    def _validate_references(self, data: ColisCreate) -> None:
        if self.client_repository.get_by_id(data.client_expediteur_id) is None:
            raise NotFoundException(f"Client expéditeur {data.client_expediteur_id} introuvable")
        if self.destinataire_repository.get_by_id(data.destinataire_id) is None:
            raise NotFoundException(f"Destinataire {data.destinataire_id} introuvable")
        if self.zone_repository.get_by_id(data.zone_id) is None:
            raise NotFoundException(f"Zone {data.zone_id} introuvable")

    def get(self, colis_id: int) -> ColisResponse:
        return to_colis_response(self._get_or_404(colis_id))

    def create(self, data: ColisCreate) -> ColisResponse:
        self._validate_references(data)
        try:
            colis = self.repository.add(to_colis_model(data))
            self.historique_repository.add(
                HistoriqueStatut(
                    colis_id=colis.id,
                    ancien_statut=None,
                    nouveau_statut=colis.statut,
                    livreur_id=None,
                )
            )
            self.repository.commit()
        except Exception:
            self.repository.rollback()
            raise
        self.repository.refresh(colis)
        logger.info(
            "Colis créé: id=%s client=%s destinataire=%s zone=%s",
            colis.id, colis.client_expediteur_id, colis.destinataire_id, colis.zone_id,
        )
        return to_colis_response(colis)
    
    def list(self, params: PaginationParams, filters: ColisFilters) -> Page[ColisResponse]:
        items, total = self.repository.list(params, filters)
        return build_page([to_colis_response(c) for c in items], total, params)

def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(
        ColisRepository(db),
        HistoriqueRepository(db),
        ClientRepository(db),
        DestinataireRepository(db),
        ZoneRepository(db),
    )