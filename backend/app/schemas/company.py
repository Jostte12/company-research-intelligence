from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CompanyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=300)
    website: str | None = Field(default=None, max_length=2048)
    registered_name: str | None = Field(default=None, max_length=300)
    industry: str | None = Field(default=None, max_length=255)
    business_category: str | None = Field(default=None, max_length=255)
    description: str | None = None
    country: str | None = Field(default=None, max_length=120)
    country_code: str | None = Field(default=None, min_length=2, max_length=2)
    city: str | None = Field(default=None, max_length=120)
    address: str | None = None
    public_email: str | None = Field(default=None, max_length=320)
    public_phone: str | None = Field(default=None, max_length=80)


class CompanyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    registered_name: str | None
    domain: str | None
    website: str | None
    industry: str | None
    business_category: str | None
    description: str | None
    country: str | None
    country_code: str | None
    city: str | None
    address: str | None
    founded_year: int | None
    employee_count: int | None
    public_email: str | None
    public_phone: str | None
    contact_page_url: str | None
    support_page_url: str | None
    products: list
    services: list
    target_market: str | None
    target_customers: str | None
    countries_served: list
    pricing: dict
    verification_status: str
    created_at: datetime
    updated_at: datetime
    last_researched_at: datetime | None
