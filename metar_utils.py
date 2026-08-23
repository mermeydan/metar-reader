import requests
from metar import Metar

METAR_API_URL = "https://aviationweather.gov/api/data/metar"


class FetchError(Exception):
    pass


class DecodeError(Exception):
    pass


def fetch_raw_metar(station_code):
    try:
        response = requests.get(
            METAR_API_URL,
            params={"ids": station_code, "format": "raw"},
            timeout=10,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise FetchError("Could not reach the weather service. Please try again later.") from exc

    text = response.text.strip()
    if not text:
        raise FetchError(f"No METAR report found for '{station_code}'. Check the airport code and try again.")

    return text.splitlines()[0].strip()


def decode_metar(raw_metar):
    try:
        obs = Metar.Metar(raw_metar)
    except Metar.ParserError as exc:
        raise DecodeError(f"Could not decode that METAR report: {exc}") from exc

    ceiling_ft = _ceiling_feet(obs)
    visibility_sm = obs.vis.value("SM") if obs.vis else None
    remarks = obs.remarks() or None

    return {
        "station_id": obs.station_id,
        "report_type": obs.report_type(),
        "observed": obs.time.strftime("%Y-%m-%d %H:%M UTC") if obs.time else "Unknown",
        "wind": obs.wind() if obs.wind_speed else "Calm",
        "visibility": obs.visibility() if obs.vis else "Not reported",
        "weather": obs.present_weather() or "No significant weather",
        "sky": obs.sky_conditions() if obs.sky else "Clear / not reported",
        "temperature_c": round(obs.temp.value("C"), 1) if obs.temp else None,
        "temperature_f": round(obs.temp.value("F"), 1) if obs.temp else None,
        "dewpoint_c": round(obs.dewpt.value("C"), 1) if obs.dewpt else None,
        "dewpoint_f": round(obs.dewpt.value("F"), 1) if obs.dewpt else None,
        "altimeter_inhg": round(obs.press.value("IN"), 2) if obs.press else None,
        "altimeter_hpa": round(obs.press.value("HPA"), 1) if obs.press else None,
        "flight_category": _flight_category(ceiling_ft, visibility_sm),
        "remarks": remarks,
    }


def _ceiling_feet(obs):
    if not obs.sky:
        return None
    ceilings = [
        height.value("FT")
        for cover, height, _ in obs.sky
        if cover in ("BKN", "OVC", "VV") and height is not None
    ]
    return min(ceilings) if ceilings else None


def _flight_category(ceiling_ft, visibility_sm):
    if ceiling_ft is None and visibility_sm is None:
        return None
    ceiling_ft = ceiling_ft if ceiling_ft is not None else float("inf")
    visibility_sm = visibility_sm if visibility_sm is not None else float("inf")

    if ceiling_ft < 500 or visibility_sm < 1:
        return "LIFR"
    if ceiling_ft < 1000 or visibility_sm < 3:
        return "IFR"
    if ceiling_ft <= 3000 or visibility_sm <= 5:
        return "MVFR"
    return "VFR"
