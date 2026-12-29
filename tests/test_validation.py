import pytest

from airport_ai_lab.validation import (
    InvalidFlightError,
    flights_by_hour,
    load_valid_flights,
    parse_delay,
    validate_flight,
)

VALID = {
    "flight": "LH 2091",
    "destination": "MUC",
    "scheduled": "07:35",
    "delay_min": "0",
    "gate": "A12",
}


# parse_delay


def test_parse_delay_number():
    assert parse_delay("25") == 25


def test_parse_delay_ignores_spaces():
    assert parse_delay(" 7 ") == 7


def test_parse_delay_empty_means_no_delay():
    assert parse_delay("") == 0


def test_parse_delay_rejects_text():
    with pytest.raises(InvalidFlightError, match="not a whole number"):
        parse_delay("n/a")


def test_parse_delay_rejects_negative():
    with pytest.raises(InvalidFlightError, match="cannot be negative"):
        parse_delay("-5")


# validate_flight


def test_validate_flight_returns_cleaned_copy():
    result = validate_flight(VALID)
    assert result["delay_min"] == 0
    assert VALID["delay_min"] == "0"


def test_validate_flight_missing_field():
    incomplete = {key: value for key, value in VALID.items() if key != "gate"}
    with pytest.raises(InvalidFlightError, match="missing fields: gate"):
        validate_flight(incomplete)


def test_validate_flight_empty_gate():
    with pytest.raises(InvalidFlightError, match="LH 2091: gate is empty"):
        validate_flight({**VALID, "gate": "  "})


def test_validate_flight_bad_delay_names_the_flight():
    with pytest.raises(InvalidFlightError, match="LH 2091: delay is not a whole number"):
        validate_flight({**VALID, "delay_min": "soon"})


# load_valid_flights


def test_load_valid_flights_keeps_going_after_errors():
    raw = [
        VALID,
        {**VALID, "flight": "EW 7042", "delay_min": "-3"},
        {**VALID, "flight": "KL 1780", "scheduled": "10:05"},
    ]
    valid, errors = load_valid_flights(raw)
    assert [f["flight"] for f in valid] == ["LH 2091", "KL 1780"]
    assert errors == ["record 2: EW 7042: delay cannot be negative: -3"]


def test_load_valid_flights_empty_batch():
    assert load_valid_flights([]) == ([], [])


# flights_by_hour


def test_flights_by_hour():
    flights = [
        {"flight": "LH 2091", "scheduled": "07:35"},
        {"flight": "EW 7042", "scheduled": "07:50"},
        {"flight": "KL 1780", "scheduled": "10:05"},
    ]
    assert flights_by_hour(flights) == {"07": ["LH 2091", "EW 7042"], "10": ["KL 1780"]}


def test_flights_by_hour_empty():
    assert flights_by_hour([]) == {}
