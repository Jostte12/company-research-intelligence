from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.errors import success
from app.database.session import get_db
from app.schemas.company import CompanyCreate, CompanyOut
from app.services.companies import CompanyService

router = APIRouter(prefix="/companies")


def serialize_company(company) -> dict:
    return CompanyOut.model_validate(company).model_dump(mode="json")


@router.get("")
def list_companies(
    db: Annotated[Session, Depends(get_db)],
    query: str | None = None,
    domain: str | None = None,
    industry: str | None = None,
    country: str | None = None,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    service = CompanyService(db)
    companies, total = service.list(query, domain, industry, country, limit, offset)
    return success(
        {
            "items": [serialize_company(company) for company in companies],
            "total": total,
            "limit": limit,
            "offset": offset,
        }
    )


@router.post("")
def create_company(payload: CompanyCreate, db: Annotated[Session, Depends(get_db)]):
    attributes = payload.model_dump(exclude={"name", "website"}, exclude_none=True)
    company = CompanyService(db).upsert_company(
        name=payload.name,
        website=payload.website,
        **attributes,
    )
    return success(serialize_company(company), status_code=201)


@router.get("/{company_id}")
def get_company(company_id: str, db: Annotated[Session, Depends(get_db)]):
    company = CompanyService(db).get(company_id)
    if company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return success(serialize_company(company))
