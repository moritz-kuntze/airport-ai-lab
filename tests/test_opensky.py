import httpx
import pytest

from airport_ai_lab.opensky import (
    BASE_URL,
    HAMBURG_AIRPORT_AREA,
    AircraftState,
    OpenSkyClient,
    OpenSkyError,
    count_on_ground,
)


def state_row(icao24, callsign, lon, lat, altitude, on_ground, velocity) -> list:
    """One row in the format OpenSky sends. Unused positions are filled with None."""
    row = [None] * 17
    row[0], row[1], row[2] = icao24, callsign, "Germany"
    row[5], row[6], row[7], row[8], row[9] = lon, lat, altitude, on_ground, velocity
    return row


SAMPLE_RESPONSE = {
    "time": 1798531200,
    "states": [
        state_row("3c6444", "DLH2091 ", 9.9882, 53.6304, None, True, 0.0),
        state_row("4ca7b5", "EWG7042 ", 10.1, 53.7, 1524.0, False, 120.5),
    ],
}


def make_client(handler) -> OpenSkyClient:
    """An OpenSkyClient whose HTTP calls go to a fake server instead of the internet."""
    transport = httpx.MockTransport(handler)
    return OpenSkyClient(http_client=httpx.Client(transport=transport, base_url=BASE_URL))


# AircraftState


def test_from_state_vector_cleans_callsign():
    state = AircraftState.from_state_vector(SAMPLE_RESPONSE["states"][0])
    assert state.callsign == "DLH2091"
    assert state.on_ground is True
    assert state.altitude_m is None


def test_from_state_vector_empty_callsign_becomes_none():
    row = state_row("abc123", "        ", None, None, None, False, None)
    assert AircraftState.from_state_vector(row).callsign is None


# OpenSkyClient


def test_get_states_sends_area_and_parses_response():
    seen = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["path"] = request.url.path
        seen["params"] = dict(request.url.params)
        return httpx.Response(200, json=SAMPLE_RESPONSE)

    with make_client(handler) as client:
        states = client.get_states(HAMBURG_AIRPORT_AREA)

    assert seen["path"] == "/api/states/all"
    assert seen["params"] == {"lamin": "53.38", "lamax": "53.88", "lomin": "9.59", "lomax": "10.39"}
    assert [s.callsign for s in states] == ["DLH2091", "EWG7042"]


def test_get_states_with_no_aircraft():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"time": 1798531200, "states": None})

    with make_client(handler) as client:
        assert client.get_states(HAMBURG_AIRPORT_AREA) == []


def test_get_states_rate_limit():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429)

    with make_client(handler) as client, pytest.raises(OpenSkyError, match="rate limit"):
        client.get_states(HAMBURG_AIRPORT_AREA)


def test_get_states_server_error():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503)

    with make_client(handler) as client, pytest.raises(OpenSkyError, match="HTTP 503"):
        client.get_states(HAMBURG_AIRPORT_AREA)


def test_get_states_timeout():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    with make_client(handler) as client, pytest.raises(OpenSkyError, match="did not answer"):
        client.get_states(HAMBURG_AIRPORT_AREA)


def test_get_states_no_connection():
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("no route to host", request=request)

    with make_client(handler) as client, pytest.raises(OpenSkyError, match="could not reach"):
        client.get_states(HAMBURG_AIRPORT_AREA)


# count_on_ground


def test_count_on_ground():
    states = [AircraftState.from_state_vector(row) for row in SAMPLE_RESPONSE["states"]]
    assert count_on_ground(states) == {"on_ground": 1, "airborne": 1}


def test_count_on_ground_empty():
    assert count_on_ground([]) == {"on_ground": 0, "airborne": 0}
