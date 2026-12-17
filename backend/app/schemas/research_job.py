from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ResearchJobOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    request_name: str | None
    request_domain: str | None
    country: str | None
    industry: str | None
    selected_sources: list
    status: str
    progress: int
    total_items: int
    processed_items: int
    company_id: str | None
    error: str | None
    candidates: list
    attempts: int
    max_attempts: int
    cancel_requested: bool
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
