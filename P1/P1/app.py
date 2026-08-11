import os
import random
import time
import requests

from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename


app = Flask(__name__)

# ==============================
# Configurations
# ==============================

app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


# ==============================
# Mock Diseases for Simulation
# ==============================

DISEASES = [
    {
        "name": "Early Blight (Alternaria solani)",
        "confidence": 94.2,
        "description": "Fungal disease causing target-like concentric rings on lower leaves.",
        "treatment": (
            "Apply copper-based fungicides immediately. "
            "Remove infected lower leaves to improve airflow "
            "and reduce soil splash."
        )
    },
    {
        "name": "Late Blight (Phytophthora infestans)",
        "confidence": 89.7,
        "description": (
            "Aggressive water mold causing rapidly spreading "
            "dark, water-soaked lesions."
        ),
        "treatment": (
            "Apply chlorothalonil or mancozeb. "
            "Ensure excellent drainage and avoid overhead watering."
        )
    },
    {
        "name": "Powdery Mildew",
        "confidence": 91.5,
        "description": (
            "Fungal infection presenting as white, powdery spots "
            "on upper leaf surfaces."
        ),
        "treatment": (
            "Use sulfur-based fungicides or neem oil. "
            "Space plants appropriately to decrease humidity."
        )
    },
    {
        "name": "Leaf Spot (Septoria)",
        "confidence": 88.3,
        "description": (
            "Small, circular spots with dark borders and tan centers "
            "on older leaves."
        ),
        "treatment": (
            "Apply fungicidal sprays containing chlorothalonil. "
            "Practice crop rotation and clear garden debris."
        )
    }
]


# ==============================
# Fetch Weather
# ==============================

def fetch_weather(lat, lng):
    """Fetch real-time weather using Open-Meteo API."""

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={lat}"
        f"&longitude={lng}"
        "&current_weather=true"
        "&hourly=temperature_2m,"
        "relative_humidity_2m,"
        "precipitation_probability"
    )

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()

        return response.json()

    except requests.RequestException as e:
        print(f"Weather API error: {e}")
        return None


# ==============================
# Determine Action Window
# ==============================

def determine_action_window(weather_data):
    """Determine the best time to spray based on weather data."""

    if not weather_data or "current_weather" not in weather_data:
        return (
            "Unable to determine optimal action window "
            "due to missing weather data."
        )

    current = weather_data["current_weather"]

    temp = current.get("temperature", 0)
    wind_speed = current.get("windspeed", 0)

    # Check wind speed
    if wind_speed > 15:
        return (
            f"Warning: Wind speeds are high "
            f"({wind_speed} km/h). Avoid spraying "
            "to prevent chemical drift."
        )

    # Check temperature
    elif temp > 30:
        return (
            f"Warning: Temperatures are very high "
            f"({temp}°C). Spraying now may cause "
            "phytotoxicity (leaf burn). Wait for evening."
        )

    elif temp < 10:
        return (
            "Temperatures are low. Fungal activity might be reduced, "
            "but check specific fungicide temperature requirements."
        )

    # Check precipitation probability
    try:
        precip_probs = weather_data["hourly"][
            "precipitation_probability"
        ][:6]

        if any(p > 40 for p in precip_probs):
            return (
                "Warning: High chance of rain in the next 6 hours. "
                "Delay spraying to avoid washing away treatment."
            )

    except (KeyError, TypeError):
        pass

    return "Conditions are Optimal. Safe to apply treatments now."


# ==============================
# Home Page
# ==============================

@app.route("/")
def index():
    return render_template("index.html")


# ==============================
# Analyze Crop
# ==============================

@app.route("/api/analyze", methods=["POST"])
def analyze():

    # --------------------------
    # 1. Handle Image
    # --------------------------

    if "image" not in request.files:
        return jsonify({
            "error": "No image part in the request"
        }), 400

    file = request.files["image"]

    if file.filename == "":
        return jsonify({
            "error": "No selected file"
        }), 400

    if file:
        filename = secure_filename(file.filename)

        file_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            filename
        )

        file.save(file_path)

    # --------------------------
    # 2. Handle Location
    # --------------------------

    lat = request.form.get("lat")
    lng = request.form.get("lng")

    if not lat or not lng:
        return jsonify({
            "error": "Location data missing"
        }), 400

    # --------------------------
    # 3. Fetch Weather
    # --------------------------

    weather_data = fetch_weather(lat, lng)

    # --------------------------
    # 4. Simulate AI Analysis
    # --------------------------

    # In a real application, the image would be
    # passed to an ML model here.

    diagnosis = random.choice(DISEASES)

    # --------------------------
    # 5. Determine Action Window
    # --------------------------

    action_window = determine_action_window(
        weather_data
    )

    # --------------------------
    # 6. Current Weather
    # --------------------------

    current_weather = (
        weather_data.get("current_weather", {})
        if weather_data
        else {}
    )

    # --------------------------
    # 7. Prepare Response
    # --------------------------

    response_data = {
        "status": "success",

        "diagnosis": {
            "disease": diagnosis["name"],
            "confidence": diagnosis["confidence"],
            "description": diagnosis["description"]
        },

        "treatment": diagnosis["treatment"],

        "weather": {
            "temperature": current_weather.get(
                "temperature",
                "N/A"
            ),

            "windspeed": current_weather.get(
                "windspeed",
                "N/A"
            ),

            "condition": "Clear/Cloudy"
        },

        "action_window": action_window
    }

    # --------------------------
    # 8. Simulate Processing Delay
    # --------------------------

    time.sleep(1.5)

    return jsonify(response_data)


# ==============================
# Run Flask Application
# ==============================

if __name__ == "__main__":
    app.run(
        debug=True,
        port=5000
    )