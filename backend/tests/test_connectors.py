import asyncio

import pytest

from app.connectors.base import BaseConnector, ConnectorDescriptor, ConnectorStatus
from app.connectors.registry import ConnectorRegistry


class FakeConnector(BaseConnector):
    def __init__(self, provider: str, status: ConnectorStatus) -> None:
        self.descriptor = ConnectorDescriptor(
            provider=provider,
            display_name=provider.title(),
            category="company_information",
            status=status,
            access_method="test-double",
            credential_requirements=(),
            capabilities={"company_search": True},
            documentation_url="https://example.test/docs",
        )

    async def test_connection(self) -> ConnectorDescriptor:
        return self.descriptor


def test_registry_keeps_providers_independent() -> None:
    registry = ConnectorRegistry()
    wikidata = FakeConnector("wikidata", ConnectorStatus.OPERATIONAL)
    trustpilot = FakeConnector("trustpilot", ConnectorStatus.REQUIRES_API_CREDENTIALS)

    registry.register(wikidata)
    registry.register(trustpilot)

    assert registry.get("wikidata") is wikidata
    assert registry.get("trustpilot") is trustpilot
    assert len(registry.list()) == 2
    status = asyncio.run(registry.test_connection("trustpilot")).status
    assert status == ConnectorStatus.REQUIRES_API_CREDENTIALS


def test_registry_rejects_duplicate_provider_ids() -> None:
    registry = ConnectorRegistry()
    registry.register(FakeConnector("wikidata", ConnectorStatus.OPERATIONAL))

    with pytest.raises(ValueError, match="already registered"):
        registry.register(FakeConnector("wikidata", ConnectorStatus.OPERATIONAL))


def test_unknown_connector_is_an_explicit_error() -> None:
    registry = ConnectorRegistry()

    with pytest.raises(LookupError, match="Unknown connector"):
        registry.get("missing")
