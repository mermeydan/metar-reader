# METAR Reader

A small Flask app that looks up an airport's current METAR report and decodes it into plain English.

## Run it

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 and enter a 4-letter ICAO airport code (e.g. `KJFK`, `EGLL`, `RJTT`).

## How it works

- Raw METAR text is fetched from the [aviationweather.gov](https://aviationweather.gov/data/api/) data API — no API key required.
- The `metar` Python library parses the raw report into wind, visibility, weather, sky condition, temperature, dew point, and altimeter.
- Flight category (VFR / MVFR / IFR / LIFR) is derived from ceiling height and visibility.
