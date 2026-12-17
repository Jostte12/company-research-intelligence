from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any


class ConnectorStatus(StrEnum):
    OPERATIONAL = "operational"
    REQUIRES_API_CREDENTIALS = "requires_api_credentials"
    REQUIRES_OAUTH = "requires_oauth_authorization"
    REQUIRES_PLATFORM_APPROVAL = "requires_platform_approval"
    REQUIRES_PAID_SUBSCRIPTION = "requires_paid_subscription"
    TEMPORARILY_UNAVAILABLE = "temporarily_unavailable"
    RESTRICTED_BY_PROVIDER = "restricted_by_provider"
    UNSUPPORTED = "unsupported"
    NOT_IMPLEMENTED = "not_yet_implemented"


@dataclass(frozen=True)
class ConnectorDescriptor:
    provider: str
    display_name: str
    category: str
    status: ConnectorStatus
    access_method: str
    credential_requirements: tuple[str, ...]
    capabilities: dict[str, bool]
    documentation_url: str
    setup_instructions: str = ""
    last_tested_at: datetime | None = None
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["status"] = self.status.value
        payload["credential_requirements"] = list(self.credential_requirements)
        payload["last_tested_at"] = (
            self.last_tested_at.isoformat() if self.last_tested_at else None
        )
        return payload


class BaseConnector(ABC):
    descriptor: ConnectorDescriptor

    @abstractmethod
    async def test_connection(self) -> ConnectorDescriptor:
        raise NotImplementedError
