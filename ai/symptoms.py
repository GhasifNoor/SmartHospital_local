"""Symptom list shared by the training script and the web app."""

SYMPTOMS = [
    "chest_pain", "palpitations", "shortness_of_breath", "high_blood_pressure", "swelling_in_legs",
    "headache", "dizziness", "numbness", "seizures", "memory_problems", "blurred_vision",
    "skin_rash", "itching", "acne", "hair_loss", "skin_discoloration",
    "joint_pain", "back_pain", "muscle_pain", "swollen_joint", "difficulty_walking",
    "abdominal_pain", "acidity", "nausea", "vomiting", "diarrhea", "constipation",
    "sore_throat", "ear_pain", "hearing_loss", "nasal_congestion", "sneezing",
    "chronic_cough", "wheezing", "coughing_blood",
    "fever", "fatigue", "body_ache", "chills", "loss_of_appetite",
]


def label(symptom):
    """'shortness_of_breath' -> 'Shortness of breath'"""
    return symptom.replace("_", " ").capitalize()
