"""Integration tests for app.py.

These tests drive the app through Flask's test client and mock only the
network boundary (``fetch_raw_metar``), feeding it canned raw METAR text.
The real ``decode_metar`` logic still runs against that text, so the
assertions verify actual interpretation (wind, visibility, flight category,
etc.), not a mocked result.
"""

import pytest

from metar_utils import FetchError

# --- Mock METAR readings -----------------------------------------------
# Verified against the `metar` library to produce the classifications noted.

VFR_CALM_CLEAR_RAW = "KDEN 231053Z 00000KT 10SM CLR 22/08 A3012 RMK AO2 SLP198 T02220078"

IFR_RAIN_RAW = (
    "SPECI KJFK 231119Z 24011KT 2SM RA BR SCT010 BKN031 OVC047 20/19 A2983 "
    "RMK AO2 WSHFT 1104 CIG 023 W P0042 T02000189 $"
)

MVFR_HAZE_RAW = "KXYZ 231053Z 09010KT 4SM HZ BKN015 22/18 A3000"

LIFR_FOG_RAW = "KXYZ 231053Z 09005KT 1/2SM FG VV002 18/17 A2990"

UNPARSEABLE_RAW = "NOT A METAR STRING AT ALL"


def test_get_shows_empty_form(client):
    response = client.get("/")

    assert response.status_code == 200
    assert b'name="station_code"' in response.data
    assert b'class="decoded"' not in response.data
    assert b'class="error"' not in response.data


def test_blank_station_code_shows_error(client, monkeypatch):
    calls = []
    monkeypatch.setattr("app.fetch_raw_metar", lambda code: calls.append(code))

    response = client.post("/", data={"station_code": ""})

    assert response.status_code == 200
    assert b"Please enter an airport code." in response.data
    assert calls == []


@pytest.mark.parametrize("bad_code", ["JFK", "1234", "K1", "TOOLONG"])
def test_invalid_format_station_code_shows_error(client, monkeypatch, bad_code):
    calls = []
    monkeypatch.setattr("app.fetch_raw_metar", lambda code: calls.append(code))

    response = client.post("/", data={"station_code": bad_code})

    assert response.status_code == 200
    assert b"Enter a valid 4-letter ICAO airport code" in response.data
    assert calls == []


def test_ifr_report_interpreted_correctly(client, monkeypatch):
    calls = []

    def fake_fetch(code):
        calls.append(code)
        return IFR_RAIN_RAW

    monkeypatch.setattr("app.fetch_raw_metar", fake_fetch)

    response = client.post("/", data={"station_code": "kjfk"})
    body = response.data.decode()

    assert response.status_code == 200
    assert calls == ["KJFK"]  # input is normalized to uppercase
    assert "KJFK" in body
    assert "WSW at 11 knots" in body
    assert "2 miles" in body
    assert "rain; mist" in body
    assert "20.0" in body  # temperature in Celsius
    assert 'badge-ifr">IFR</span>' in body


def test_calm_wind_clear_sky_is_vfr(client, monkeypatch):
    monkeypatch.setattr("app.fetch_raw_metar", lambda code: VFR_CALM_CLEAR_RAW)

    response = client.post("/", data={"station_code": "KDEN"})
    body = response.data.decode()

    assert response.status_code == 200
    assert "<dd>calm</dd>" in body
    assert 'badge-vfr">VFR</span>' in body


def test_mvfr_classification(client, monkeypatch):
    monkeypatch.setattr("app.fetch_raw_metar", lambda code: MVFR_HAZE_RAW)

    response = client.post("/", data={"station_code": "KXYZ"})

    assert response.status_code == 200
    assert b'badge-mvfr">MVFR</span>' in response.data


def test_lifr_classification(client, monkeypatch):
    monkeypatch.setattr("app.fetch_raw_metar", lambda code: LIFR_FOG_RAW)

    response = client.post("/", data={"station_code": "KXYZ"})

    assert response.status_code == 200
    assert b'badge-lifr">LIFR</span>' in response.data


def test_fetch_failure_shows_friendly_error(client, monkeypatch):
    def raise_fetch_error(code):
        raise FetchError("Could not reach the weather service. Please try again later.")

    monkeypatch.setattr("app.fetch_raw_metar", raise_fetch_error)

    response = client.post("/", data={"station_code": "KJFK"})
    body = response.data.decode()

    assert response.status_code == 200
    assert "Could not reach the weather service" in body
    assert 'class="raw-metar"' not in body
    assert 'class="decoded"' not in body


def test_unparseable_report_shows_friendly_error(client, monkeypatch):
    monkeypatch.setattr("app.fetch_raw_metar", lambda code: UNPARSEABLE_RAW)

    response = client.post("/", data={"station_code": "KJFK"})
    body = response.data.decode()

    assert response.status_code == 200
    assert "Could not decode that METAR report" in body
    assert 'class="decoded"' not in body
