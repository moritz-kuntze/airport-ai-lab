"""Reading flight files and writing reports."""

import json
import logging
from datetime import datetime
from pathlib import Path

from airport_ai_lab.models import Flight, load_flights

logger = logging.getLogger(__name__)


class FlightFileError(Exception):
    """Raised when a flight file cannot be read or has the wrong structure."""


def setup_logging(level: str = "INFO") -> None:
    """Configure log output for scripts and services."""
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
    )
    logging.getLogger("httpx").setLevel(logging.WARNING)


def read_flights_file(path: Path) -> tuple[list[Flight], list[str]]:
    """Read a JSON file that contains a list of flight records.

    Returns the valid flights and the error messages for skipped records.
    Raises FlightFileError if the file is missing, not JSON, or not a list.
    """
    logger.info("Reading flights from %s", path)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as err:
        raise FlightFileError(f"file not found: {path}") from err

    try:
        data = json.loads(text)
    except json.JSONDecodeError as err:
        raise FlightFileError(f"not valid JSON: {path} (line {err.lineno})") from err

    if not isinstance(data, list):
        raise FlightFileError(f"expected a list of flights in {path}")

    flights, errors = load_flights(data)
    for error in errors:
        logger.warning("Skipped invalid record: %s", error)
    logger.info("Loaded %d valid flights, skipped %d", len(flights), len(errors))
    return flights, errors


def build_report(flights: list[Flight], errors: list[str], generated_at: datetime) -> dict:
    """Summarize flights for a daily report."""
    delayed = [flight for flight in flights if flight.is_delayed]
    total_delay = sum(flight.delay_min for flight in flights)
    average = total_delay / len(flights) if flights else 0.0
    return {
        "generated_at": generated_at.isoformat(timespec="seconds"),
        "total_flights": len(flights),
        "delayed_flights": len(delayed),
        "average_delay_min": round(average, 1),
        "board": [flight.board_line() for flight in flights],
        "skipped_records": errors,
    }


def write_report(report: dict, path: Path) -> None:
    """Write a report as formatted JSON, creating the folder if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2, ensure_ascii=False)
    path.write_text(text + "\n", encoding="utf-8")
    logger.info("Report written to %s", path)
