from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.connectors.results import CompanyResearchResult
from app.core.errors import APIProblem
from app.models.common import utcnow
from app.models.company import Company
from app.models.research_job import ResearchJob
from app.schemas.research import ResearchQuery
from app.services.companies import CompanyService


@dataclass
class ResearchOutcome:
    job: ResearchJob
    company: Company | None


class ResearchService:
    def __init__(self, session: Session, connectors: dict) -> None:
        self.session = session
        self.connectors = connectors
        self.companies = CompanyService(session)

    def research(self, query: ResearchQuery) -> ResearchOutcome:
        job = ResearchJob(
            request_name=query.name,
            request_domain=query.domain,
            country=query.country,
            industry=query.industry,
            selected_sources=query.sources,
            status="running",
            started_at=utcnow(),
        )
        self.session.add(job)
        self.session.commit()
        company = None
        try:
            for provider in query.sources:
                connector = self.connectors.get(provider)
                if connector is None or not hasattr(connector, "research"):
                    raise APIProblem(
                        400,
                        "connector_unavailable",
                        f"Connector '{provider}' cannot perform company research",
                    )
                result: CompanyResearchResult = connector.research(query)
                company = self._persist_result(result)
                job.company_id = company.id
                break
            if company is None:
                raise APIProblem(404, "company_not_found", "No company information was found")
            job.status = "succeeded"
            job.progress = 100
            job.processed_items = 1
            job.completed_at = utcnow()
            self.session.commit()
            self.session.refresh(job)
            return ResearchOutcome(job=job, company=company)
        except APIProblem as exc:
            job.status = "failed"
            job.error = exc.message
            job.candidates = (
                exc.details.get("candidates", [])
                if exc.details and isinstance(exc.details, dict)
                else []
            )
            job.completed_at = utcnow()
            self.session.commit()
            raise
        except Exception as exc:
            job.status = "failed"
            job.error = str(exc)
            job.completed_at = utcnow()
            self.session.commit()
            raise

    def _persist_result(self, result: CompanyResearchResult) -> Company:
        data = dict(result.company_data)
        name = data.pop("name", None)
        if not name:
            raise APIProblem(502, "invalid_provider_response", "Provider returned no company name")
        website = data.pop("website", None)
        domain = data.pop("domain", None)
        data["last_researched_at"] = result.retrieved_at
        data["verification_status"] = "supported_by_one_source"
        company = self.companies.upsert_company(
            name=name,
            website=website,
            domain=domain,
            **data,
        )
        source = self.companies.add_source(
            company_id=company.id,
            provider=result.provider,
            source_url=result.source_url,
            data_category="company_information",
            extraction_method=f"{result.provider}_api",
            verification_status=result.match_status,
        )
        evidence_values = {"name": name, "website": website, "domain": domain, **data}
        for field_name, normalized_value in evidence_values.items():
            if (
                field_name in {"last_researched_at", "verification_status"}
                or normalized_value is None
            ):
                continue
            original_value = result.raw_fields.get(field_name, normalized_value)
            self.companies.add_extracted_field(
                company_id=company.id,
                source_id=source.id,
                field_name=field_name,
                original_value=original_value,
                normalized_value=normalized_value,
                verification_status=result.match_status,
                extraction_method=f"{result.provider}_api",
            )
        self.session.refresh(company)
        return company

    def list_jobs(self, limit: int = 50, offset: int = 0) -> tuple[list[ResearchJob], int]:
        total = self.session.scalar(select(func.count()).select_from(ResearchJob)) or 0
        jobs = list(
            self.session.scalars(
                select(ResearchJob)
                .order_by(ResearchJob.created_at.desc())
                .limit(limit)
                .offset(offset)
            ).all()
        )
        return jobs, total

    def get_job(self, job_id: str) -> ResearchJob | None:
        return self.session.get(ResearchJob, job_id)
