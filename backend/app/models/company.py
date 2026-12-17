from datetime import datetime

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base
from app.models.common import new_id, utcnow


class Company(Base):
    __tablename__ = "companies"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    name: Mapped[str] = mapped_column(String(300), index=True)
    registered_name: Mapped[str | None] = mapped_column(String(300))
    domain: Mapped[str | None] = mapped_column(String(255), unique=True, index=True)
    website: Mapped[str | None] = mapped_column(String(2048))
    industry: Mapped[str | None] = mapped_column(String(255), index=True)
    business_category: Mapped[str | None] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    country: Mapped[str | None] = mapped_column(String(120), index=True)
    country_code: Mapped[str | None] = mapped_column(String(2), index=True)
    city: Mapped[str | None] = mapped_column(String(120))
    address: Mapped[str | None] = mapped_column(Text)
    founded_year: Mapped[int | None]
    employee_count: Mapped[int | None]
    public_email: Mapped[str | None] = mapped_column(String(320))
    public_phone: Mapped[str | None] = mapped_column(String(80))
    contact_page_url: Mapped[str | None] = mapped_column(String(2048))
    support_page_url: Mapped[str | None] = mapped_column(String(2048))
    products: Mapped[list] = mapped_column(JSON, default=list)
    services: Mapped[list] = mapped_column(JSON, default=list)
    target_market: Mapped[str | None] = mapped_column(Text)
    target_customers: Mapped[str | None] = mapped_column(Text)
    countries_served: Mapped[list] = mapped_column(JSON, default=list)
    pricing: Mapped[dict] = mapped_column(JSON, default=dict)
    verification_status: Mapped[str] = mapped_column(String(50), default="not_verified")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )
    last_researched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    sources: Mapped[list["ResearchSource"]] = relationship(
        back_populates="company", cascade="all, delete-orphan"
    )
    extracted_fields: Mapped[list["ExtractedField"]] = relationship(
        back_populates="company", cascade="all, delete-orphan"
    )


class ResearchSource(Base):
    __tablename__ = "research_sources"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), index=True)
    provider: Mapped[str] = mapped_column(String(100), index=True)
    source_url: Mapped[str] = mapped_column(String(2048))
    data_category: Mapped[str] = mapped_column(String(100))
    extraction_method: Mapped[str] = mapped_column(String(100))
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    verification_status: Mapped[str] = mapped_column(
        String(50), default="supported_by_one_source"
    )
    available: Mapped[bool] = mapped_column(default=True)

    company: Mapped[Company] = relationship(back_populates="sources")
    extracted_fields: Mapped[list["ExtractedField"]] = relationship(
        back_populates="source", cascade="all, delete-orphan"
    )


class ExtractedField(Base):
    __tablename__ = "extracted_fields"
    __table_args__ = (
        UniqueConstraint("company_id", "source_id", "field_name", name="uq_field_source"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), index=True)
    source_id: Mapped[str] = mapped_column(ForeignKey("research_sources.id"), index=True)
    field_name: Mapped[str] = mapped_column(String(100))
    original_value: Mapped[object] = mapped_column(JSON)
    normalized_value: Mapped[object] = mapped_column(JSON)
    extraction_method: Mapped[str] = mapped_column(String(100), default="connector")
    verification_status: Mapped[str] = mapped_column(
        String(50), default="supported_by_one_source"
    )
    retrieved_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    company: Mapped[Company] = relationship(back_populates="extracted_fields")
    source: Mapped[ResearchSource] = relationship(back_populates="extracted_fields")
