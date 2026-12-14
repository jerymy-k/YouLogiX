from sqlalchemy.orm import Session

from app.modules.colis.models import Colis


class ColisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, colis_id: int) -> Colis | None:
        return self.db.get(Colis, colis_id)

    def add(self, colis: Colis) -> Colis:
        self.db.add(colis)
        self.db.flush()
        return colis

    def commit(self) -> None:
        self.db.commit()

    def rollback(self) -> None:
        self.db.rollback()

    def refresh(self, colis: Colis) -> None:
        self.db.refresh(colis)