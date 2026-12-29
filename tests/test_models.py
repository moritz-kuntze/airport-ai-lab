from datetime import time

import pytest
from pydantic import ValidationError

from airport_ai_lab.models import Flight, Gate, load_flights

RAW = {
    "flight": "LH 2091",
    "destination": "MUC",
    "scheduled": "07:35",
    "delay_min": "0",
    "gate": "A12",
}


# Gate


def test_gate_from_code():
    gate = Gate.from_code("a12")
    assert gate == Gate(area="A", number=12)
    assert gate.code == "A12"


def test_gate_code_keeps_two_digits():
    assert Gate(area="B", number=3).code == "B03"


def test_gate_from_code_rejects_nonsense():
    with pytest.raises(ValueError, match="not a valid gate code"):
        Gate.from_code("12A")


def test_gate_is_frozen():
    gate = Gate(area="A", number=12)
    with pytest.raises(AttributeError):
        gate.number = 13


# Flight


def test_flight_converts_types():
    flight = Flight.model_validate(RAW)
    assert flight.scheduled == time(7, 35)
    assert flight.delay_min == 0
    assert flight.is_delayed is False


def test_flight_empty_delay_means_zero():
    assert Flight.model_validate({**RAW, "delay_min": " "}).delay_min == 0


def test_flight_strips_spaces():
    assert Flight.model_validate({**RAW, "gate": " A12 "}).gate == "A12"


def test_flight_rejects_negative_delay():
    with pytest.raises(ValidationError, match="greater than or equal to 0"):
        Flight.model_validate({**RAW, "delay_min": "-3"})


def test_flight_rejects_bad_destination():
    with pytest.raises(ValidationError, match="destination"):
        Flight.model_validate({**RAW, "destination": "Munich"})


def test_flight_rejects_missing_field():
    incomplete = {key: value for key, value in RAW.items() if key != "gate"}
    with pytest.raises(ValidationError, match="gate"):
        Flight.model_validate(incomplete)


def test_board_line():
    delayed = Flight.model_validate({**RAW, "delay_min": "25"})
    assert delayed.board_line() == "LH 2091 to MUC at 07:35, gate A12, delayed 25 min"


# load_flights


def test_load_flights_keeps_going_after_errors():
    raw = [
        RAW,
        {**RAW, "flight": "EW 7042", "delay_min": "-3"},
        {**RAW, "flight": "KL 1780", "scheduled": "10:05"},
    ]
    flights, errors = load_flights(raw)
    assert [f.flight for f in flights] == ["LH 2091", "KL 1780"]
    assert errors == ["record 2: delay_min: Input should be greater than or equal to 0"]
