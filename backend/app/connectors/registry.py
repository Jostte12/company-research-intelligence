from functools import lru_cache

from app.connectors.base import BaseConnector, ConnectorDescriptor, ConnectorStatus
from app.core.config import Settings, get_settings


class ConnectorRegistry:
    def __init__(self) -> None:
        self._connectors: dict[str, BaseConnector] = {}

    def register(self, connector: BaseConnector) -> None:
        provider = connector.descriptor.provider
        if provider in self._connectors:
            raise ValueError(f"Connector '{provider}' is already registered")
        self._connectors[provider] = connector

    def get(self, provider: str) -> BaseConnector:
        try:
            return self._connectors[provider]
        except KeyError as exc:
            raise LookupError(f"Unknown connector: {provider}") from exc

    def list(self) -> list[BaseConnector]:
        return [self._connectors[key] for key in sorted(self._connectors)]

    async def test_connection(self, provider: str) -> ConnectorDescriptor:
        return await self.get(provider).test_connection()


class StaticConnector(BaseConnector):
    def __init__(self, descriptor: ConnectorDescriptor) -> None:
        self.descriptor = descriptor

    async def test_connection(self) -> ConnectorDescriptor:
        return self.descriptor


def _descriptor(
    provider: str,
    display_name: str,
    category: str,
    status: ConnectorStatus,
    access_method: str,
    documentation_url: str,
    credentials: tuple[str, ...] = (),
    **capabilities: bool,
) -> ConnectorDescriptor:
    return ConnectorDescriptor(
        provider=provider,
        display_name=display_name,
        category=category,
        status=status,
        access_method=access_method,
        credential_requirements=credentials,
        capabilities=capabilities,
        documentation_url=documentation_url,
    )


def build_default_registry(settings: Settings) -> ConnectorRegistry:
    registry = ConnectorRegistry()
    unavailable = [
        _descriptor(
            "wikidata",
            "Wikidata",
            "company_information",
            ConnectorStatus.NOT_IMPLEMENTED,
            "Official Wikidata SPARQL/EntityData APIs; implementation pending",
            "https://www.wikidata.org/wiki/Wikidata:Data_access",
            company_search=True,
            company_details=True,
        ),
        _descriptor(
            "website",
            "Official Company Website",
            "company_information",
            ConnectorStatus.NOT_IMPLEMENTED,
            "Bounded public HTTP retrieval with robots and SSRF protections; "
            "implementation pending",
            "https://www.rfc-editor.org/rfc/rfc9309",
            company_details=True,
            public_contacts=True,
        ),
        _descriptor(
            "linkedin",
            "LinkedIn",
            "professional_network",
            ConnectorStatus.REQUIRES_PLATFORM_APPROVAL,
            "Official Organization Lookup API with three-legged OAuth and approved permissions",
            "https://learn.microsoft.com/en-us/linkedin/marketing/community-management/organizations/organization-lookup-api",
            ("LinkedIn developer application", "API product approval", "OAuth access token"),
            company_profiles=True,
        ),
        _descriptor(
            "trustpilot",
            "Trustpilot",
            "reviews",
            ConnectorStatus.REQUIRES_API_CREDENTIALS,
            "Official Trustpilot Business/Data Solutions APIs; "
            "review scope depends on subscription",
            "https://developers.trustpilot.com/data-solutions-get-started",
            ("Trustpilot API key", "Applicable API product"),
            company_ratings=True,
            individual_reviews=True,
            rating_distribution=True,
        ),
        _descriptor(
            "google_places",
            "Google Reviews (Places)",
            "reviews",
            ConnectorStatus.REQUIRES_API_CREDENTIALS,
            "Official Places API (New); up to five reviews, "
            "storage and attribution restrictions apply",
            "https://developers.google.com/maps/documentation/places/web-service/place-details",
            ("Google Places API key", "Billing-enabled Google Cloud project"),
            company_ratings=True,
            individual_reviews=True,
        ),
        _descriptor(
            "yelp",
            "Yelp",
            "reviews",
            ConnectorStatus.REQUIRES_API_CREDENTIALS,
            "Official Yelp Fusion API; connector implementation pending",
            "https://docs.developer.yelp.com/",
            ("Yelp Fusion API key",),
            company_ratings=True,
            individual_reviews=True,
        ),
    ]
    for connector in unavailable:
        registry.register(StaticConnector(connector))

    for provider, display_name, category in [
        ("facebook", "Facebook", "social_media"),
        ("instagram", "Instagram", "social_media"),
        ("youtube", "YouTube", "social_media"),
        ("x", "X", "social_media"),
        ("tripadvisor", "Tripadvisor", "reviews"),
        ("g2", "G2", "reviews"),
        ("capterra", "Capterra", "reviews"),
        ("glassdoor", "Glassdoor", "reviews"),
        ("bbb", "Better Business Bureau", "reviews"),
        ("crunchbase", "Crunchbase", "company_information"),
    ]:
        registry.register(
            StaticConnector(
                _descriptor(
                    provider,
                    display_name,
                    category,
                    ConnectorStatus.NOT_IMPLEMENTED,
                    "No authorized connector implemented; "
                    "public visibility is not API authorization",
                    "https://github.com/Jostte12/company-research-intelligence",
                    company_profiles=True,
                )
            )
        )
    return registry


@lru_cache
def get_registry() -> ConnectorRegistry:
    return build_default_registry(get_settings())
