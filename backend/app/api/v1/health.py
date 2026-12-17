from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.errors import success
from app.database.session import get_db

router = APIRouter()


@router.get("/health")
def health_check(
    db: Annotated[Session, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
):
    with db.connection() as connection:
        connection.execute(text("SELECT 1"))
    return success(
        {
            "service": settings.app_name,
            "version": settings.version,
            "status": "ok",
            "database": "available",
        }
    )
