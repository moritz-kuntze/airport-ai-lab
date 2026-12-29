import json
from pathlib import Path

import pytest

from airport_ai_lab import cli
from airport_ai_lab.opensky import AircraftState, OpenSkyError

SAMPLE_FILE = Path(__file__).parent.parent / "data" / "sample_flights.json"


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch, tmp_path):
    """Run every CLI test in an empty folder, so no real .env or reports are used."""
    monkeypatch.chdir(tmp_path)


def test_report_writes_file(tmp_path, capsys):
    output = tmp_path / "report.json"
    exit_code = cli.main(["report", str(SAMPLE_FILE), "--output", str(output)])
    assert exit_code == 0
    assert json.loads(output.read_text(encoding="utf-8"))["total_flights"] == 4
    assert "4 flights, 2 delayed, 1 skipped" in capsys.readouterr().out


def test_report_uses_reports_dir_from_settings(monkeypatch, tmp_path):
    monkeypatch.setenv("AIRPORT_REPORTS_DIR", str(tmp_path / "daily"))
    assert cli.main(["report", str(SAMPLE_FILE)]) == 0
    assert len(list((tmp_path / "daily").glob("report-*.json"))) == 1


def test_report_missing_file_returns_error(capsys):
    assert cli.main(["report", "missing.json"]) == 1
    assert "Error: file not found" in capsys.readouterr().err


class FakeOpenSkyClient:
    """Stands in for OpenSkyClient so the test needs no internet."""

    def __init__(self, timeout_s: float) -> None:
        self.timeout_s = timeout_s

    def __enter__(self):
        return self

    def __exit__(self, *exc_info):
        return None

    def get_states(self, area):
        return [
            AircraftState(
                icao24="3c6444",
                callsign="DLH2091",
                origin_country="Germany",
                longitude=None,
                latitude=None,
                altitude_m=None,
                on_ground=True,
                velocity_ms=0.0,
            ),
        ]


def test_live_prints_summary(monkeypatch, capsys):
    monkeypatch.setattr(cli, "OpenSkyClient", FakeOpenSkyClient)
    assert cli.main(["live"]) == 0
    out = capsys.readouterr().out
    assert "1 on the ground, 0 in the air" in out
    assert "DLH2091" in out


def test_live_error_returns_exit_code_1(monkeypatch, capsys):
    class BrokenClient(FakeOpenSkyClient):
        def get_states(self, area):
            raise OpenSkyError("OpenSky did not answer in time")

    monkeypatch.setattr(cli, "OpenSkyClient", BrokenClient)
    assert cli.main(["live"]) == 1
    assert "Error: OpenSky did not answer in time" in capsys.readouterr().err


def test_settings_hides_secrets(monkeypatch, capsys):
    monkeypatch.setenv("AZURE_OPENAI_API_KEY", "super-secret")
    assert cli.main(["settings"]) == 0
    out = capsys.readouterr().out
    assert "super-secret" not in out
    assert "azure_openai_api_key = **********" in out
