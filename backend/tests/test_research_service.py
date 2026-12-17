import pytest

from app.connectors.base import BaseConnector, ConnectorDescriptor, ConnectorStatus
from app.connectors.results import CompanyResearchResult
from app.schemas.research import ResearchQuery
from app.services.research import ResearchService


class SuccessfulConnector(BaseConnector):
    def __init__(self) -> None:
        self.descriptor = ConnectorDescriptor(
            provider="wikidata",
            display_name="Wikidata",
            category="company_information",
            status=ConnectorStatus.OPERATIONAL,
            access_method="test-double",
            credential_requirements=(),
            capabilities={"company_search": True},
            documentation_url="https://www.wikidata.org/wiki/Wikidata:Data_access",
        )

    async def test_connection(self) -> ConnectorDescriptor:
        return self.descriptor

    def research(self, query: ResearchQuery) -> CompanyResearchResult:
        return CompanyResearchResult(
            provider="wikidata",
            source_url="https://www.wikidata.org/wiki/Q42",
            company_data={
                "name": query.name or "Acme",
                "website": "https://acme.example",
                "domain": "acme.example",
                "description": "A source-backed description",
            },
            raw_fields={"wikidata_id": "Q42", "description": "Original description"},
            match_status="exact_domain",
            match_reason="Official website domain matched the requested domain",
        )


def test_research_service_persists_job_company_and_evidence(db) -> None:
    connector = SuccessfulConnector()
    service = ResearchService(db, {"wikidata": connector})

    result = service.research(ResearchQuery(name="Acme", domain="acme.example"))

    assert result.job.status == "succeeded"
    assert result.job.progress == 100
    assert result.company is not None
    assert result.company.domain == "acme.example"
    assert len(result.company.sources) == 1
    assert result.company.sources[0].source_url.endswith("Q42")
    assert len(result.company.extracted_fields) >= 3
    assert result.company.verification_status == "supported_by_one_source"


@pytest.mark.live
def test_live_wikidata_research_persists_source_backed_company(db) -> None:
    from app.connectors.wikidata import WikidataConnector

    service = ResearchService(db, {"wikidata": WikidataConnector(max_retries=2)})

    result = service.research(ResearchQuery(name="Microsoft", domain="microsoft.com"))

    assert result.job.status == "succeeded"
    assert result.company is not None
    assert result.company.domain == "microsoft.com"
    assert result.company.sources[0].provider == "wikidata"
    assert result.company.sources[0].source_url.startswith(
        "https://www.wikidata.org/wiki/Q"
    )
