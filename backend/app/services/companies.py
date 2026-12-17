from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.common import utcnow
from app.models.company import Company, ExtractedField, ResearchSource
from app.services.normalization import normalize_domain


class CompanyService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def upsert_company(
        self,
        name: str,
        website: str | None = None,
        domain: str | None = None,
        **attributes: Any,
    ) -> Company:
        normalized_domain = normalize_domain(domain or website)
        company = (
            self.session.scalar(select(Company).where(Company.domain == normalized_domain))
            if normalized_domain
            else None
        )
        if company is None:
            company = Company(name=name.strip(), website=website, domain=normalized_domain)
            self.session.add(company)
        else:
            company.name = name.strip()
            if website is not None:
                company.website = website

        allowed = {
            "registered_name",
            "industry",
            "business_category",
            "description",
            "country",
            "country_code",
            "city",
            "address",
            "founded_year",
            "employee_count",
            "public_email",
            "public_phone",
            "contact_page_url",
            "support_page_url",
            "products",
            "services",
            "target_market",
            "target_customers",
            "countries_served",
            "pricing",
            "verification_status",
            "last_researched_at",
        }
        for key, value in attributes.items():
            if key not in allowed:
                raise ValueError(f"Unsupported company field: {key}")
            if value is not None:
                setattr(company, key, value)
        company.updated_at = utcnow()
        self.session.commit()
        self.session.refresh(company)
        return company

    def get(self, company_id: str) -> Company | None:
        return self.session.get(Company, company_id)

    def count(self) -> int:
        return self.session.scalar(select(func.count()).select_from(Company)) or 0

    def list(
        self,
        query: str | None = None,
        domain: str | None = None,
        industry: str | None = None,
        country: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Company], int]:
        statement = select(Company)
        if query:
            statement = statement.where(Company.name.ilike(f"%{query}%"))
        if domain:
            statement = statement.where(Company.domain == normalize_domain(domain))
        if industry:
            statement = statement.where(Company.industry == industry)
        if country:
            statement = statement.where(Company.country == country)
        total = self.session.scalar(select(func.count()).select_from(statement.subquery())) or 0
        companies = list(
            self.session.scalars(
                statement.order_by(Company.updated_at.desc()).limit(limit).offset(offset)
            ).all()
        )
        return companies, total

    def add_source(
        self,
        company_id: str,
        provider: str,
        source_url: str,
        data_category: str,
        extraction_method: str,
        verification_status: str = "supported_by_one_source",
        available: bool = True,
    ) -> ResearchSource:
        source = ResearchSource(
            company_id=company_id,
            provider=provider,
            source_url=source_url,
            data_category=data_category,
            extraction_method=extraction_method,
            verification_status=verification_status,
            available=available,
        )
        self.session.add(source)
        self.session.commit()
        self.session.refresh(source)
        return source

    def add_extracted_field(
        self,
        company_id: str,
        source_id: str,
        field_name: str,
        original_value: Any,
        normalized_value: Any,
        verification_status: str = "supported_by_one_source",
        extraction_method: str = "connector",
    ) -> ExtractedField:
        field = ExtractedField(
            company_id=company_id,
            source_id=source_id,
            field_name=field_name,
            original_value=original_value,
            normalized_value=normalized_value,
            verification_status=verification_status,
            extraction_method=extraction_method,
        )
        self.session.add(field)
        self.session.commit()
        self.session.refresh(field)
        return field
