from app.core.config import Settings


def test_development_cors_includes_vite_origins():
    settings = Settings(
        _env_file=None,
        app_env="development",
        cors_origins="http://localhost:3000",
    )

    assert "http://localhost:5173" in settings.cors_origin_list
    assert "http://127.0.0.1:5173" in settings.cors_origin_list


def test_non_development_cors_uses_explicit_allowlist():
    settings = Settings(
        _env_file=None,
        app_env="production",
        cors_origins="https://frontend.example.com",
    )

    assert settings.cors_origin_list == ["https://frontend.example.com"]
