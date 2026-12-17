from pydantic import BaseModel, Field, model_validator


class ResearchQuery(BaseModel):
    name: str | None = Field(default=None, max_length=300)
    domain: str | None = Field(default=None, max_length=255)
    country: str | None = Field(default=None, max_length=120)
    industry: str | None = Field(default=None, max_length=255)
    sources: list[str] = Field(default=["wikidata"], min_length=1)

    @model_validator(mode="after")
    def require_target(self):
        if not (self.name and self.name.strip()) and not (self.domain and self.domain.strip()):
            raise ValueError("A company name or domain is required")
        return self
