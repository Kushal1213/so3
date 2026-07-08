import os
import pickle

from flask import Flask, jsonify, request

app = Flask(__name__)

# Load the trained model + encoders once per cold start (files live next to this module)
_here = os.path.dirname(__file__)

with open(os.path.join(_here, "model.pkl"), "rb") as f:
    model = pickle.load(f)

with open(os.path.join(_here, "encoders.pkl"), "rb") as f:
    encoders = pickle.load(f)

target_encoder = encoders["target"]

FEATURE_NAMES = [
    "Gender",
    "Age",
    "Occupation",
    "Sleep Duration",
    "Quality of Sleep",
    "Physical Activity Level",
    "Stress Level",
    "BMI Category",
    "Blood Pressure",
    "Heart Rate",
    "Daily Steps",
]


def _build_features(data):
    return [
        float(data.get("gender", 0)),
        float(data.get("age", 30)),
        float(data.get("occupation", 0)),
        float(data.get("sleep_duration", 7)),
        float(data.get("quality_of_sleep", 7)),
        float(data.get("physical_activity", 60)),
        float(data.get("stress_level", 5)),
        float(data.get("bmi_category", 0)),
        float(data.get("blood_pressure", 120)),
        float(data.get("heart_rate", 72)),
        float(data.get("daily_steps", 8000)),
    ]


@app.route("/api/predict", methods=["POST"])
def predict():
    try:
        # pandas is imported lazily so a bad request fails fast without paying
        # the (larger) import cost on every cold start.
        import pandas as pd

        data = request.get_json(force=True, silent=True) or {}
        features = _build_features(data)

        df = pd.DataFrame([features], columns=FEATURE_NAMES)

        prediction_numeric = model.predict(df)[0]
        prediction_label = target_encoder.inverse_transform([prediction_numeric])[0]

        probabilities = model.predict_proba(df)[0]
        class_probabilities = {
            str(cls): float(prob)
            for cls, prob in zip(target_encoder.classes_, probabilities)
        }

        return jsonify(
            {
                "prediction": str(prediction_label),
                "probabilities": class_probabilities,
                "status": "success",
            }
        )
    except Exception as e:  # noqa: BLE001
        return jsonify({"error": str(e), "status": "error"}), 500


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "model": "loaded"})


# Vercel's Python runtime auto-detects a WSGI-compatible `app` object and
# uses it to serve requests, so no extra handler wrapper is needed here.
