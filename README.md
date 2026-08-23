# METAR Reader

A lightweight Flask web app that looks up an airport's current METAR (weather) report and decodes it into plain, human-readable English.

Enter an ICAO airport code — like `KJFK` (New York JFK), `EGLL` (London Heathrow), or `RJTT` (Tokyo Haneda) — and the app fetches the latest raw METAR and translates it into wind, visibility, weather, sky conditions, temperature, dew point, altimeter setting, and flight category.

## What is METAR?

METAR (Meteorological Aerodrome Report) is the standardized format pilots and meteorologists use for reporting current weather conditions at airports worldwide. It's compact but cryptic — for example:

```
KJFK 231151Z 24011KT 2SM RA BR SCT010 BKN031 OVC047 20/19 A2983
```

This app turns that into something like:

> **Wind:** WSW at 11 knots · **Visibility:** 2 miles · **Weather:** rain; mist
> **Sky:** scattered clouds at 1,000 ft, broken clouds at 3,100 ft, overcast at 4,700 ft
> **Temperature:** 20.0°C · **Dew point:** 18.9°C · **Altimeter:** 29.83 inHg
> **Flight category:** IFR

## Features

- Look up any airport with a published METAR by its 4-letter ICAO code
- Displays both the original raw METAR text and a fully decoded breakdown
- Derives the flight category (**VFR** / **MVFR** / **IFR** / **LIFR**) from ceiling height and visibility
- Friendly error messages for invalid codes, unknown stations, or network issues
- No API key or account required

## How it works

- Raw METAR text is fetched live from the [aviationweather.gov](https://aviationweather.gov/data/api/) public data API.
- The [`metar`](https://pypi.org/project/metar/) Python library parses the raw report into structured fields.
- Flask renders the raw and decoded report in the browser via a simple HTML form.

## Requirements

- Python 3.9 or later
- Internet access (to reach the aviationweather.gov API)

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/mermeydan/metar-reader.git
   cd metar-reader
   ```

2. **Create and activate a virtual environment**

   ```bash
   python3 -m venv venv

   # macOS/Linux
   source venv/bin/activate

   # Windows
   venv\Scripts\activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the app**

   ```bash
   python app.py
   ```

5. **Open it in your browser**

   Navigate to [http://127.0.0.1:5000](http://127.0.0.1:5000), enter an ICAO airport code, and submit.

## Running tests

The test suite mocks the network call to aviationweather.gov with canned METAR reports, so tests run offline and exercise the real decoding logic against known conditions (VFR, MVFR, IFR, LIFR, calm wind, invalid input, and upstream failures).

```bash
pip install -r requirements-dev.txt
pytest
```

## Project structure

```
.
├── app.py               # Flask routes and request handling
├── metar_utils.py       # METAR fetching and decoding logic
├── templates/
│   └── index.html       # Search form and results page
├── static/
│   └── style.css        # Page styling
├── tests/
│   └── test_app.py      # Test suite
├── conftest.py           # Shared pytest fixtures
├── requirements.txt      # Runtime dependencies
└── requirements-dev.txt  # Runtime + test dependencies
```

## Tech stack

- [Flask](https://flask.palletsprojects.com/) — web framework
- [requests](https://requests.readthedocs.io/) — HTTP client for the METAR API
- [metar](https://pypi.org/project/metar/) — METAR parsing library

## Notes

- This app runs Flask's built-in development server, which is not intended for production use. Deploy behind a production WSGI server (e.g. Gunicorn) and a reverse proxy if hosting publicly.
- METAR data availability and update frequency depend on aviationweather.gov and the reporting station.

## License

This project is licensed under the [MIT License](LICENSE).
