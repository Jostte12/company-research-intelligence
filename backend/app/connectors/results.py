from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from app.models.common import utcnow


@dataclass
class CompanyResearchResult:
    provider: str
    source_url: str
    company_data: dict[str, Any]
    raw_fields: dict[str, Any]
    match_status: str
    match_reason: str
    retrieved_at: datetime = field(default_factory=utcnow)
