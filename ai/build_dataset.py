"""
Builds ai/data/symptom_dataset.csv.

Each department has a list of KEY symptoms (strongly linked) and COMMON
symptoms (can appear with many departments). For every sample we pick
2-4 key symptoms, sometimes add a common one, and sometimes add one
random "noise" symptom so the model learns to handle mixed inputs.

Run:  python ai/build_dataset.py
"""
import csv
import os
import random

from symptoms import SYMPTOMS

DEPARTMENT_SYMPTOMS = {
    "Cardiology": ["chest_pain", "palpitations", "shortness_of_breath", "high_blood_pressure",
                   "swelling_in_legs", "dizziness", "fatigue"],
    "Neurology": ["headache", "dizziness", "numbness", "seizures", "memory_problems",
                  "blurred_vision"],
    "Dermatology": ["skin_rash", "itching", "acne", "hair_loss", "skin_discoloration"],
    "Orthopedics": ["joint_pain", "back_pain", "muscle_pain", "swollen_joint", "difficulty_walking"],
    "Gastroenterology": ["abdominal_pain", "acidity", "nausea", "vomiting", "diarrhea",
                         "constipation", "loss_of_appetite"],
    "ENT": ["sore_throat", "ear_pain", "hearing_loss", "nasal_congestion", "sneezing", "dizziness"],
    "Pulmonology": ["chronic_cough", "wheezing", "shortness_of_breath", "coughing_blood",
                    "chest_pain", "fatigue"],
    "General Medicine": ["fever", "fatigue", "body_ache", "chills", "loss_of_appetite",
                         "headache", "sore_throat"],
}
COMMON = ["fever", "fatigue", "headache", "nausea", "body_ache"]
SAMPLES_PER_DEPARTMENT = 150


def make_sample(department, rng):
    keys = DEPARTMENT_SYMPTOMS[department]
    chosen = set(rng.sample(keys, rng.randint(2, min(4, len(keys)))))
    if rng.random() < 0.3:
        chosen.add(rng.choice(COMMON))
    if rng.random() < 0.15:
        chosen.add(rng.choice(SYMPTOMS))          # noise
    return [1 if s in chosen else 0 for s in SYMPTOMS] + [department]


def main():
    rng = random.Random(42)
    rows = [make_sample(dept, rng)
            for dept in DEPARTMENT_SYMPTOMS
            for _ in range(SAMPLES_PER_DEPARTMENT)]
    rng.shuffle(rows)

    out_path = os.path.join(os.path.dirname(__file__), "data", "symptom_dataset.csv")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(SYMPTOMS + ["department"])
        writer.writerows(rows)
    print(f"Saved {len(rows)} rows to {out_path}")


if __name__ == "__main__":
    main()
