import json
import logging
from datetime import datetime
from pathlib import Path

import pytest

from airport_ai_lab.flight_files import (
    FlightFileError,
    build_report,
    read_flights_file,
    write_report,
)
from airport_ai_lab.models import Flight

SAMPLE_FILE = Path(__file__).parent.parent / "data" / "sample_flights.json"


def make_flight(flight: str, delay: int) -> Flight:
    return Flight(flight=flight, destination="MUC", scheduled="07:35", delay_min=delay, gate="A12")


# read_flights_file


def test_read_sample_file():
    flights, errors = read_flights_file(SAMPLE_FILE)
    assert len(flights) == 4
    assert len(errors) == 1
    assert "record 5" in errors[0]
    assert "destination" in errors[0]


def test_read_logs_skipped_records(caplog):
    with caplog.at_level(logging.WARNING):
        read_flights_file(SAMPLE_FILE)
    assert "Skipped invalid record: record 5" in caplog.text


def test_read_missing_file(tmp_path):
    with pytest.raises(FlightFileError, match="file not found"):
        read_flights_file(tmp_path / "does_not_exist.json")


def test_read_invalid_json(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text('[{"flight": "LH 2091",', encoding="utf-8")
    with pytest.raises(FlightFileError, match="not valid JSON"):
        read_flights_file(path)


def test_read_json_that_is_not_a_list(tmp_path):
    path = tmp_path / "object.json"
    path.write_text('{"flight": "LH 2091"}', encoding="utf-8")
    with pytest.raises(FlightFileError, match="expected a list"):
        read_flights_file(path)


# build_report


def test_build_report():
    flights = [make_flight("LH 2091", 0), make_flight("EW 7042", 25)]
    report = build_report(flights, ["record 3: bad"], datetime(2027, 1, 4, 6, 0))
    assert report == {
        "generated_at": "2027-01-04T06:00:00",
        "total_flights": 2,
        "delayed_flights": 1,
        "average_delay_min": 12.5,
        "board": [
            "LH 2091 to MUC at 07:35, gate A12, on time",
            "EW 7042 to MUC at 07:35, gate A12, delayed 25 min",
        ],
        "skipped_records": ["record 3: bad"],
    }


def test_build_report_without_flights():
    report = build_report([], [], datetime(2027, 1, 4, 6, 0))
    assert report["total_flights"] == 0
    assert report["average_delay_min"] == 0.0


# write_report


def test_write_report_creates_folder_and_file(tmp_path):
    path = tmp_path / "reports" / "2027-01-04.json"
    report = {"total_flights": 1, "board": ["Zürich ✈"]}
    write_report(report, path)
    assert path.exists()
    assert json.loads(path.read_text(encoding="utf-8")) == report
    assert "Zürich" in path.read_text(encoding="utf-8")
