from app.core.config import Settings


def test_settings_have_safe_local_defaults() -> None:
    settings = Settings(_env_file=None)

    assert settings.app_name == "Company Research Intelligence"
    assert settings.database_url == "sqlite:///./cri.db"
    assert settings.api_prefix == "/api/v1"
    assert settings.frontend_origins == ["http://localhost:5173"]


def test_settings_parse_origin_list() -> None:
    settings = Settings(
        _env_file=None,
        frontend_origins="http://localhost:5173,http://127.0.0.1:5173",
    )

    assert settings.frontend_origins == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]
