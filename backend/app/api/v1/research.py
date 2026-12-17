from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.v1.companies import serialize_company
from app.connectors.registry import ConnectorRegistry, get_registry
from app.core.errors import success
from app.database.session import get_db
from app.schemas.research import ResearchQuery
from app.schemas.research_job import ResearchJobOut
from app.services.research import ResearchService

router = APIRouter(prefix="/research")


def serialize_job(job) -> dict:
    return ResearchJobOut.model_validate(job).model_dump(mode="json")


def service_for(db: Session, registry: ConnectorRegistry) -> ResearchService:
    connectors = {connector.descriptor.provider: connector for connector in registry.list()}
    return ResearchService(db, connectors)


@router.post("")
def research_company(
    payload: ResearchQuery,
    db: Annotated[Session, Depends(get_db)],
    registry: Annotated[ConnectorRegistry, Depends(get_registry)],
):
    outcome = service_for(db, registry).research(payload)
    return success(
        {
            "job": serialize_job(outcome.job),
            "company": serialize_company(outcome.company) if outcome.company else None,
        }
    )


@router.get("/jobs")
def list_research_jobs(
    db: Annotated[Session, Depends(get_db)],
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    jobs, total = ResearchService(db, {}).list_jobs(limit, offset)
    return success(
        {
            "items": [serialize_job(job) for job in jobs],
            "total": total,
            "limit": limit,
            "offset": offset,
        }
    )


@router.get("/jobs/{job_id}")
def get_research_job(job_id: str, db: Annotated[Session, Depends(get_db)]):
    job = ResearchService(db, {}).get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Research job not found")
    return success(serialize_job(job))
