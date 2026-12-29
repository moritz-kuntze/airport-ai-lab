"""Data models for flights and gates."""

from dataclasses import dataclass
from datetime import time

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


@dataclass(frozen=True)
class Gate:
    """A gate, split into its area letter and number, e.g. A12 -> area "A", number 12."""

    area: str
    number: int

    @classmethod
    def from_code(cls, code: str) -> "Gate":
        """Create a Gate from a code like "A12"."""
        code = code.strip().upper()
        if len(code) < 2 or not code[0].isalpha() or not code[1:].isdigit():
            raise ValueError(f"not a valid gate code: {code!r}")
        return cls(area=code[0], number=int(code[1:]))

    @property
    def code(self) -> str:
        """The gate as shown on signs, e.g. "A12"."""
        return f"{self.area}{self.number:02d}"


class Flight(BaseModel):
    """One departure, validated when it is created."""

    model_config = ConfigDict(str_strip_whitespace=True, frozen=True)

    flight: str = Field(pattern=r"^[A-Z0-9]{2} \d{1,4}$")
    destination: str = Field(pattern=r"^[A-Z]{3}$")
    scheduled: time
    delay_min: int = Field(default=0, ge=0)
    gate: str = Field(min_length=1)

    @field_validator("delay_min", mode="before")
    @classmethod
    def empty_delay_means_zero(cls, value: object) -> object:
        """Treat an empty delay field from a feed as 'no delay'."""
        if isinstance(value, str) and value.strip() == "":
            return 0
        return value

    @property
    def is_delayed(self) -> bool:
        """True if the flight leaves later than scheduled."""
        return self.delay_min > 0

    def board_line(self) -> str:
        """Return the line shown on the departures board."""
        status = f"delayed {self.delay_min} min" if self.is_delayed else "on time"
        return (
            f"{self.flight} to {self.destination} "
            f"at {self.scheduled:%H:%M}, gate {self.gate}, {status}"
        )


def load_flights(raw_flights: list[dict]) -> tuple[list[Flight], list[str]]:
    """Turn raw records into Flight objects.

    Returns the valid flights and one error message per invalid record.
    """
    flights: list[Flight] = []
    errors: list[str] = []
    for number, raw in enumerate(raw_flights, start=1):
        try:
            flights.append(Flight.model_validate(raw))
        except ValidationError as err:
            problems = "; ".join(
                f"{'.'.join(str(part) for part in error['loc'])}: {error['msg']}"
                for error in err.errors()
            )
            errors.append(f"record {number}: {problems}")
    return flights, errors
