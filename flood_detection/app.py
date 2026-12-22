from flask import Flask, render_template, request
import os
import joblib
import numpy as np
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "model")

app = Flask(__name__)

# Load trained model
model = joblib.load(os.path.join(MODEL_DIR, "flood_model.pkl"))
district_encoder = joblib.load(os.path.join(MODEL_DIR, "district_encoder.pkl"))
area_encoder = joblib.load(os.path.join(MODEL_DIR, "area_encoder.pkl"))
flood_encoder = joblib.load(os.path.join(MODEL_DIR, "flood_encoder.pkl"))

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# ---------------- GET LAT LON ----------------
def get_lat_lon(place):
    url = f"http://api.openweathermap.org/geo/1.0/direct?q={place}&limit=1&appid={OPENWEATHER_API_KEY}"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        res = response.json()
    except requests.RequestException as exc:
        return None, None, f"Weather service is unavailable. Please try again. ({exc.__class__.__name__})"

    if not isinstance(res, list) or len(res) == 0:
        return None, None, f"Location not found: '{place}'. Check the district and area spelling."
    return res[0]["lat"], res[0]["lon"], None

# ---------------- GET WEATHER ----------------
def get_weather(lat, lon):
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_API_KEY}&units=metric"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        return None, f"Weather data could not be retrieved. Please try again. ({exc.__class__.__name__})"

    try:
        temperature = data["main"]["temp"]
        humidity = data["main"]["humidity"]
    except (KeyError, TypeError):
        return None, "Weather data is incomplete. Please try again."

    rainfall = data.get("rain", {}).get("1h", 0)
    return (temperature, humidity, rainfall), None

# ---------------- HOME ----------------
@app.route("/", methods=["GET", "POST"])
def index():

    result = None
    map_data = None

    if request.method == "POST":

        district = request.form.get("district", "").strip()
        area = request.form.get("area", "").strip()

        if not district or not area:
            return render_template(
                "index.html",
                error="Please enter both a district and an area.",
                result=None,
                map_data=None,
            )

        if not OPENWEATHER_API_KEY:
            return render_template(
                "index.html",
                error="Weather service configuration is missing. Set the OPENWEATHER_API_KEY environment variable.",
                result=None,
                map_data=None,
            )

        lat, lon, location_error = get_lat_lon(f"{area}, {district}")
        if location_error:
            return render_template(
                "index.html",
                error=location_error,
                result=None,
                map_data=None,
            )

        weather, weather_error = get_weather(lat, lon)
        if weather_error:
            return render_template(
                "index.html",
                error=weather_error,
                result=None,
                map_data=None,
            )

        temperature, humidity, rainfall = weather

        district_enc = district_encoder.transform([district])[0] if district in district_encoder.classes_ else 0
        area_enc = area_encoder.transform([area])[0] if area in area_encoder.classes_ else 0

        input_data = np.array([[district_enc, area_enc, rainfall, temperature, humidity, lat, lon]])

        pred = model.predict(input_data)
        flood_level = flood_encoder.inverse_transform(pred)[0]

        result = {
            "flood": flood_level,
            "temp": temperature,
            "humidity": humidity,
            "rainfall": rainfall,
            "district": district,
            "area": area
        }

        map_data = {
            "lat": lat,
            "lon": lon,
            "district": district,
            "area": area
        }

    return render_template("index.html", result=result, map_data=map_data)


if __name__ == "__main__":
    app.run(debug=True)
