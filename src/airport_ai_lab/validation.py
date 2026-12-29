"""Validation and cleanup of raw flight data."""

REQUIRED_FIELDS = ("flight", "destination", "scheduled", "delay_min", "gate")


class InvalidFlightError(ValueError):
    """Raised when flight data is missing fields or has invalid values."""


def parse_delay(value: str) -> int:
    """Convert a delay from a data feed into whole minutes.

    Empty text means no delay. Raises InvalidFlightError for text that is not
    a whole number, and for negative delays.
    """
    text = value.strip()
    if text == "":
        return 0

    try:
        minutes = int(text)
    except ValueError as err:
        raise InvalidFlightError(f"delay is not a whole number: {value!r}") from err

    if minutes < 0:
        raise InvalidFlightError(f"delay cannot be negative: {minutes}")
    return minutes


def validate_flight(flight: dict) -> dict:
    """Check that a flight has all required fields and sensible values.

    Returns a cleaned copy with delay_min as a whole number.
    Raises InvalidFlightError if something is wrong.
    """
    missing = [field for field in REQUIRED_FIELDS if field not in flight]
    if missing:
        raise InvalidFlightError(f"missing fields: {', '.join(missing)}")

    if not str(flight["gate"]).strip():
        raise InvalidFlightError(f"{flight['flight']}: gate is empty")

    try:
        delay = parse_delay(str(flight["delay_min"]))
    except InvalidFlightError as err:
        raise InvalidFlightError(f"{flight['flight']}: {err}") from err

    cleaned = dict(flight)
    cleaned["delay_min"] = delay
    return cleaned


def load_valid_flights(raw_flights: list[dict]) -> tuple[list[dict], list[str]]:
    """Validate a batch of flights.

    Returns the valid flights and one error message per invalid record.
    A single bad record never stops the whole batch.
    """
    valid: list[dict] = []
    errors: list[str] = []
    for number, raw in enumerate(raw_flights, start=1):
        try:
            valid.append(validate_flight(raw))
        except InvalidFlightError as err:
            errors.append(f"record {number}: {err}")
    return valid, errors


def flights_by_hour(flights: list[dict]) -> dict[str, list[str]]:
    """Group flight numbers by the hour of their scheduled departure.

    Example: {"07": ["LH 2091", "EW 7042"], "10": ["KL 1780"]}
    """
    by_hour: dict[str, list[str]] = {}
    for flight in flights:
        hour = flight["scheduled"][:2]
        by_hour.setdefault(hour, []).append(flight["flight"])
    return by_hour
