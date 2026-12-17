from app.services.companies import CompanyService


def test_domain_normalization_and_idempotent_company_upsert(db) -> None:
    service = CompanyService(db)
    first = service.upsert_company(
        name="Acme Analytics",
        website="https://www.Acme.example/about",
        industry="Research",
    )
    second = service.upsert_company(
        name="Acme Analytics Ltd",
        website="https://acme.example/contact",
        registered_name="Acme Analytics Limited",
    )

    assert first.id == second.id
    assert first.domain == "acme.example"
    assert second.registered_name == "Acme Analytics Limited"
    assert service.count() == 1


def test_similar_names_do_not_merge_without_matching_identifiers(db) -> None:
    service = CompanyService(db)
    first = service.upsert_company(name="Acme Analytics")
    second = service.upsert_company(name="Acme Analytics")

    assert first.id != second.id
    assert service.count() == 2


def test_sources_and_extracted_fields_retain_attribution(db) -> None:
    service = CompanyService(db)
    company = service.upsert_company(name="Acme", website="https://acme.example")
    source = service.add_source(
        company_id=company.id,
        provider="manual",
        source_url="https://acme.example/about",
        data_category="company_information",
        extraction_method="manual_entry",
    )
    field = service.add_extracted_field(
        company_id=company.id,
        source_id=source.id,
        field_name="industry",
        original_value="Research and consulting",
        normalized_value="Research",
        verification_status="supported_by_one_source",
    )

    assert source.company_id == company.id
    assert source.retrieved_at is not None
    assert field.original_value == "Research and consulting"
    assert field.normalized_value == "Research"
