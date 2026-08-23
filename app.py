from flask import Flask, render_template, request

from metar_utils import DecodeError, FetchError, decode_metar, fetch_raw_metar

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    context = {"station_code": "", "raw_metar": None, "decoded": None, "error": None}

    if request.method == "POST":
        station_code = request.form.get("station_code", "").strip().upper()
        context["station_code"] = station_code

        if not station_code:
            context["error"] = "Please enter an airport code."
        elif not (len(station_code) == 4 and station_code.isalpha()):
            context["error"] = "Enter a valid 4-letter ICAO airport code, e.g. KJFK, EGLL, RJTT."
        else:
            try:
                raw = fetch_raw_metar(station_code)
                context["raw_metar"] = raw
                context["decoded"] = decode_metar(raw)
            except (FetchError, DecodeError) as exc:
                context["error"] = str(exc)

    return render_template("index.html", **context)


if __name__ == "__main__":
    app.run(debug=True)
