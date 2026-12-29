"""Loads the trained model once and predicts departments for the web app."""
import os

import joblib
import numpy as np

MODEL_PATH = os.path.join(os.path.dirname(__file__), "symptom_model.joblib")
_bundle = None


def _load():
    global _bundle
    if _bundle is None:
        _bundle = joblib.load(MODEL_PATH)
    return _bundle


def predict_department(selected_symptoms, top_n=3):
    """
    selected_symptoms: list like ['chest_pain', 'palpitations']
    returns: [{'department': 'Cardiology', 'confidence': 91.4}, ...]
    """
    bundle = _load()
    model, symptoms = bundle["model"], bundle["symptoms"]

    # One row, one column per symptom: 1 if selected else 0
    features = np.array([[1 if s in selected_symptoms else 0 for s in symptoms]])
    probabilities = model.predict_proba(features)[0]

    best = np.argsort(probabilities)[::-1][:top_n]
    return [{"department": str(model.classes_[i]), "confidence": round(float(probabilities[i]) * 100, 1)}
            for i in best]
