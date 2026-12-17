from fastapi import APIRouter

from app.api.v1 import companies, connectors, health, research

api_router = APIRouter()
api_router.include_router(health.router, tags=["system"])
api_router.include_router(connectors.router, tags=["connectors"])
api_router.include_router(companies.router, tags=["companies"])
api_router.include_router(research.router, tags=["research"])
