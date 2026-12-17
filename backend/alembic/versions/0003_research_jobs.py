from alembic import op
import sqlalchemy as sa

revision = "0003_research_jobs"
down_revision = "0002_companies"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "research_jobs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("request_name", sa.String(length=300)),
        sa.Column("request_domain", sa.String(length=255)),
        sa.Column("country", sa.String(length=120)),
        sa.Column("industry", sa.String(length=255)),
        sa.Column("selected_sources", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=30), nullable=False),
        sa.Column("progress", sa.Integer(), nullable=False),
        sa.Column("total_items", sa.Integer(), nullable=False),
        sa.Column("processed_items", sa.Integer(), nullable=False),
        sa.Column("company_id", sa.String(length=36), sa.ForeignKey("companies.id")),
        sa.Column("error", sa.Text()),
        sa.Column("candidates", sa.JSON(), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False),
        sa.Column("max_attempts", sa.Integer(), nullable=False),
        sa.Column("cancel_requested", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True)),
        sa.Column("completed_at", sa.DateTime(timezone=True)),
    )
    op.create_index("ix_research_jobs_status", "research_jobs", ["status"])


def downgrade() -> None:
    op.drop_table("research_jobs")
