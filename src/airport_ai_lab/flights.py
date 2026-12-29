"""Departures board functions."""


def format_flight(flight: dict) -> str:
    """Return one line for a departures board.

    Example: "LH 2091 to MUC at 07:35, gate A12, on time"
    If delay_min is greater than 0, end with "delayed 25 min" instead of "on time".
    """
    if flight["delay_min"] > 0:
        status = f"delayed {flight['delay_min']} min"
    else:
        status = "on time"

    return (
        f"{flight['flight']} to {flight['destination']} "
        f"at {flight['scheduled']}, gate {flight['gate']}, {status}"
    )


def delayed_flights(flights: list[dict], min_delay: int = 15) -> list[dict]:
    """Return only the flights delayed by at least min_delay minutes, in original order."""
    return [flight for flight in flights if flight["delay_min"] >= min_delay]


def count_by_destination(flights: list[dict]) -> dict[str, int]:
    """Return how many flights go to each destination, e.g. {"MUC": 2, "AMS": 1}."""
    counts: dict[str, int] = {}
    for flight in flights:
        destination = flight["destination"]
        counts[destination] = counts.get(destination, 0) + 1
    return counts


def average_delay(flights: list[dict]) -> float:
    """Return the average delay in minutes. Return 0.0 for an empty list."""
    if not flights:
        return 0.0
    total = sum(flight["delay_min"] for flight in flights)
    return total / len(flights)


def flights_at_gate(flights: list[dict], gate_prefix: str) -> list[str]:
    """Return the flight numbers whose gate starts with gate_prefix.

    Example: "A" -> ["LH 2091", "LH 2093"]
    """
    return [flight["flight"] for flight in flights if flight["gate"].startswith(gate_prefix)]
