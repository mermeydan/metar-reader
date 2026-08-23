"""Flask web application for looking up and decoding METAR weather reports.

Serves a single page where a user enters an ICAO airport code; the app
fetches the station's latest raw METAR from aviationweather.gov and renders
both the raw text and a human-readable decoded version.
"""

from flask import Flask, render_template, request

from metar_utils import DecodeError, FetchError, decode_metar, fetch_raw_metar

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    """Render the search form and, on submission, the decoded METAR result.

    GET requests just show the empty form. POST requests validate the
    submitted airport code, fetch and decode its METAR, and re-render the
    page with either the result or an error message.
    """
    # Default template context for a fresh GET request (empty form, no result).
    context = {"station_code": "", "raw_metar": None, "decoded": None, "error": None}

    if request.method == "POST":
        station_code = request.form.get("station_code", "").strip().upper()
        context["station_code"] = station_code

        if not station_code:
            context["error"] = "Please enter an airport code."
        elif not (len(station_code) == 4 and station_code.isalpha()):
            # ICAO airport codes are always 4 letters (e.g. KJFK, EGLL) — the
            # aviationweather.gov API does not accept 3-letter IATA codes.
            context["error"] = "Enter a valid 4-letter ICAO airport code, e.g. KJFK, EGLL, RJTT."
        else:
            try:
                raw = fetch_raw_metar(station_code)
                context["raw_metar"] = raw
                context["decoded"] = decode_metar(raw)
            except (FetchError, DecodeError) as exc:
                # Surface network failures and unparseable reports as a
                # friendly on-page message instead of a 500 error.
                context["error"] = str(exc)

    return render_template("index.html", **context)


if __name__ == "__main__":
    # debug=True enables the auto-reloader and interactive debugger for local
    # development only — never run with debug=True in production.
    app.run(debug=True)
