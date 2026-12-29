"""Command-line interface: `uv run airport-ai-lab --help`."""

import argparse
import logging
import sys
from datetime import datetime
from pathlib import Path

from airport_ai_lab.flight_files import (
    FlightFileError,
    build_report,
    read_flights_file,
    setup_logging,
    write_report,
)
from airport_ai_lab.opensky import (
    HAMBURG_AIRPORT_AREA,
    OpenSkyClient,
    OpenSkyError,
    count_on_ground,
)
from airport_ai_lab.settings import Settings

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Describe the commands and options the tool understands."""
    parser = argparse.ArgumentParser(
        prog="airport-ai-lab",
        description="Flight data tools for the airport AI lab.",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    report = commands.add_parser("report", help="build a daily report from a flight file")
    report.add_argument("file", type=Path, help="JSON file with flight records")
    report.add_argument("--output", type=Path, help="where to write the report")

    commands.add_parser("live", help="show aircraft around Hamburg Airport right now")
    commands.add_parser("settings", help="show the active settings (secrets hidden)")
    return parser


def run_report(file: Path, output: Path | None, settings: Settings) -> int:
    flights, errors = read_flights_file(file)
    now = datetime.now()
    report = build_report(flights, errors, generated_at=now)
    target = output or settings.reports_dir / f"report-{now:%Y-%m-%d}.json"
    write_report(report, target)
    print(f"{report['total_flights']} flights, {report['delayed_flights']} delayed, ", end="")
    print(f"{len(errors)} skipped. Report: {target}")
    return 0


def run_live(settings: Settings) -> int:
    with OpenSkyClient(timeout_s=settings.opensky_timeout_s) as client:
        states = client.get_states(HAMBURG_AIRPORT_AREA)
    counts = count_on_ground(states)
    print(f"{counts['on_ground']} on the ground, {counts['airborne']} in the air")
    for state in states:
        where = "ground" if state.on_ground else f"{state.altitude_m} m"
        print(f"  {state.callsign or '(no callsign)':<10} {where}")
    return 0


def run_settings(settings: Settings) -> int:
    for name, value in settings.model_dump().items():
        print(f"{name} = {value}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns the exit code: 0 for success, 1 for a handled error."""
    args = build_parser().parse_args(argv)
    settings = Settings()
    setup_logging(settings.log_level)

    try:
        if args.command == "report":
            return run_report(args.file, args.output, settings)
        if args.command == "live":
            return run_live(settings)
        return run_settings(settings)
    except (FlightFileError, OpenSkyError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
