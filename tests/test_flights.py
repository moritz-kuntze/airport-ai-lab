from airport_ai_lab.flights import (
    average_delay,
    count_by_destination,
    delayed_flights,
    flights_at_gate,
    format_flight,
)

FLIGHTS = [
    {
        "flight": "LH 2091",
        "destination": "MUC",
        "scheduled": "07:35",
        "delay_min": 0,
        "gate": "A12",
    },
    {
        "flight": "EW 7042",
        "destination": "STR",
        "scheduled": "08:10",
        "delay_min": 25,
        "gate": "B03",
    },
    {
        "flight": "LH 2093",
        "destination": "MUC",
        "scheduled": "09:35",
        "delay_min": 5,
        "gate": "A14",
    },
    {
        "flight": "KL 1780",
        "destination": "AMS",
        "scheduled": "10:05",
        "delay_min": 40,
        "gate": "C07",
    },
]


def test_format_flight_on_time():
    assert format_flight(FLIGHTS[0]) == "LH 2091 to MUC at 07:35, gate A12, on time"


def test_format_flight_delayed():
    assert format_flight(FLIGHTS[1]) == "EW 7042 to STR at 08:10, gate B03, delayed 25 min"


def test_delayed_flights_default_threshold():
    result = delayed_flights(FLIGHTS)
    assert [f["flight"] for f in result] == ["EW 7042", "KL 1780"]


def test_delayed_flights_custom_threshold():
    assert len(delayed_flights(FLIGHTS, min_delay=1)) == 3


def test_count_by_destination():
    assert count_by_destination(FLIGHTS) == {"MUC": 2, "STR": 1, "AMS": 1}


def test_average_delay():
    assert average_delay(FLIGHTS) == 17.5


def test_average_delay_empty():
    assert average_delay([]) == 0.0


def test_flights_at_gate():
    assert flights_at_gate(FLIGHTS, "A") == ["LH 2091", "LH 2093"]
    assert flights_at_gate(FLIGHTS, "D") == []
