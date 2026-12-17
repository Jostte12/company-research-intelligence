from alembic import op
import sqlalchemy as sa

revision = "0002_companies"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("registered_name", sa.String(length=300)),
        sa.Column("domain", sa.String(length=255)),
        sa.Column("website", sa.String(length=2048)),
        sa.Column("industry", sa.String(length=255)),
        sa.Column("business_category", sa.String(length=255)),
        sa.Column("description", sa.Text()),
        sa.Column("country", sa.String(length=120)),
        sa.Column("country_code", sa.String(length=2)),
        sa.Column("city", sa.String(length=120)),
        sa.Column("address", sa.Text()),
        sa.Column("founded_year", sa.Integer()),
        sa.Column("employee_count", sa.Integer()),
        sa.Column("public_email", sa.String(length=320)),
        sa.Column("public_phone", sa.String(length=80)),
        sa.Column("contact_page_url", sa.String(length=2048)),
        sa.Column("support_page_url", sa.String(length=2048)),
        sa.Column("products", sa.JSON(), nullable=False),
        sa.Column("services", sa.JSON(), nullable=False),
        sa.Column("target_market", sa.Text()),
        sa.Column("target_customers", sa.Text()),
        sa.Column("countries_served", sa.JSON(), nullable=False),
        sa.Column("pricing", sa.JSON(), nullable=False),
        sa.Column("verification_status", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_researched_at", sa.DateTime(timezone=True)),
        sa.UniqueConstraint("domain", name="uq_companies_domain"),
    )
    op.create_index("ix_companies_name", "companies", ["name"])
    op.create_index("ix_companies_domain", "companies", ["domain"])
    op.create_index("ix_companies_industry", "companies", ["industry"])
    op.create_index("ix_companies_country", "companies", ["country"])
    op.create_index("ix_companies_country_code", "companies", ["country_code"])

    op.create_table(
        "research_sources",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("company_id", sa.String(length=36), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("source_url", sa.String(length=2048), nullable=False),
        sa.Column("data_category", sa.String(length=100), nullable=False),
        sa.Column("extraction_method", sa.String(length=100), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verification_status", sa.String(length=50), nullable=False),
        sa.Column("available", sa.Boolean(), nullable=False),
    )
    op.create_index("ix_research_sources_company_id", "research_sources", ["company_id"])
    op.create_index("ix_research_sources_provider", "research_sources", ["provider"])

    op.create_table(
        "extracted_fields",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("company_id", sa.String(length=36), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("source_id", sa.String(length=36), sa.ForeignKey("research_sources.id"), nullable=False),
        sa.Column("field_name", sa.String(length=100), nullable=False),
        sa.Column("original_value", sa.JSON()),
        sa.Column("normalized_value", sa.JSON()),
        sa.Column("extraction_method", sa.String(length=100), nullable=False),
        sa.Column("verification_status", sa.String(length=50), nullable=False),
        sa.Column("retrieved_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("company_id", "source_id", "field_name", name="uq_field_source"),
    )
    op.create_index("ix_extracted_fields_company_id", "extracted_fields", ["company_id"])
    op.create_index("ix_extracted_fields_source_id", "extracted_fields", ["source_id"])


def downgrade() -> None:
    op.drop_table("extracted_fields")
    op.drop_table("research_sources")
    op.drop_table("companies")
