"""Client for live aircraft positions from the OpenSky Network."""

import logging
from dataclasses import dataclass

import httpx
from pydantic import BaseModel

logger = logging.getLogger(__name__)

BASE_URL = "https://opensky-network.org/api"


class OpenSkyError(Exception):
    """Raised when live data cannot be fetched from OpenSky."""


@dataclass(frozen=True)
class BoundingBox:
    """A rectangular area on the map, in decimal degrees."""

    lat_min: float
    lat_max: float
    lon_min: float
    lon_max: float

    def as_params(self) -> dict[str, float]:
        """The area as query parameters for the OpenSky API."""
        return {
            "lamin": self.lat_min,
            "lamax": self.lat_max,
            "lomin": self.lon_min,
            "lomax": self.lon_max,
        }


HAMBURG_AIRPORT_AREA = BoundingBox(lat_min=53.38, lat_max=53.88, lon_min=9.59, lon_max=10.39)


class AircraftState(BaseModel):
    """Position and status of one aircraft at one moment."""

    icao24: str
    callsign: str | None
    origin_country: str
    longitude: float | None
    latitude: float | None
    altitude_m: float | None
    on_ground: bool
    velocity_ms: float | None

    @classmethod
    def from_state_vector(cls, vector: list) -> "AircraftState":
        """Create an AircraftState from one row of the OpenSky "states" list."""
        callsign = (vector[1] or "").strip() or None
        return cls(
            icao24=vector[0],
            callsign=callsign,
            origin_country=vector[2],
            longitude=vector[5],
            latitude=vector[6],
            altitude_m=vector[7],
            on_ground=vector[8],
            velocity_ms=vector[9],
        )


class OpenSkyClient:
    """Fetches live aircraft states. Use it in a 'with' block so the connection is closed."""

    def __init__(self, http_client: httpx.Client | None = None, timeout_s: float = 10.0) -> None:
        self._http = http_client or httpx.Client(
            base_url=BASE_URL,
            timeout=timeout_s,
            headers={"User-Agent": "airport-ai-lab (learning project)"},
        )

    def __enter__(self) -> "OpenSkyClient":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self._http.close()

    def get_states(self, area: BoundingBox) -> list[AircraftState]:
        """Return all aircraft currently inside the given area."""
        logger.info("Fetching aircraft states for %s", area)
        try:
            response = self._http.get("/states/all", params=area.as_params())
            response.raise_for_status()
        except httpx.TimeoutException as err:
            raise OpenSkyError("OpenSky did not answer in time") from err
        except httpx.HTTPStatusError as err:
            status = err.response.status_code
            if status == 429:
                raise OpenSkyError("OpenSky rate limit reached, try again later") from err
            raise OpenSkyError(f"OpenSky returned HTTP {status}") from err
        except httpx.RequestError as err:
            raise OpenSkyError(f"could not reach OpenSky: {err}") from err

        vectors = response.json().get("states") or []
        states = [AircraftState.from_state_vector(vector) for vector in vectors]
        logger.info("Received %d aircraft states", len(states))
        return states


def count_on_ground(states: list[AircraftState]) -> dict[str, int]:
    """Count aircraft on the ground and in the air."""
    on_ground = sum(1 for state in states if state.on_ground)
    return {"on_ground": on_ground, "airborne": len(states) - on_ground}
