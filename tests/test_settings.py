import pytest
from pydantic import ValidationError

from airport_ai_lab.settings import Settings


def test_defaults(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    settings = Settings()
    assert settings.log_level == "INFO"
    assert settings.opensky_timeout_s == 10.0
    assert settings.azure_openai_api_key is None


def test_reads_environment_variables(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AIRPORT_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("AIRPORT_OPENSKY_TIMEOUT_S", "5")
    settings = Settings()
    assert settings.log_level == "DEBUG"
    assert settings.opensky_timeout_s == 5.0


def test_reads_env_file(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".env").write_text(
        "AIRPORT_REPORTS_DIR=out\nAZURE_OPENAI_API_KEY=super-secret\n", encoding="utf-8"
    )
    settings = Settings()
    assert str(settings.reports_dir) == "out"
    assert settings.azure_openai_api_key.get_secret_value() == "super-secret"


def test_secret_is_hidden_when_printed(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AZURE_OPENAI_API_KEY", "super-secret")
    settings = Settings()
    assert "super-secret" not in str(settings)
    assert "super-secret" not in str(settings.model_dump())


def test_empty_value_means_not_set(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AZURE_OPENAI_ENDPOINT", "")
    assert Settings().azure_openai_endpoint is None


def test_rejects_invalid_values(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("AIRPORT_LOG_LEVEL", "LOUD")
    with pytest.raises(ValidationError, match="log_level"):
        Settings()
