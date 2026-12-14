from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.db.session import get_db
from app.modules.chatbot.router import router as chatbot_router
from app.modules.client.router import router as client_router
from app.modules.colis.router import router as colis_router
from app.modules.destinataire.router import router as destinataire_router
from app.modules.historique.router import router as historique_router
from app.modules.livreur.router import router as livreur_router
from app.modules.zone.router import router as zone_router

settings = get_settings()
setup_logging()

app = FastAPI(title=settings.APP_NAME, version="0.1.0", debug=settings.DEBUG)
register_exception_handlers(app)
app.include_router(zone_router)
app.include_router(client_router)
app.include_router(destinataire_router)
app.include_router(livreur_router)
app.include_router(colis_router)
app.include_router(historique_router)
app.include_router(chatbot_router)


@app.get("/health", tags=["Health"])
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}
