"""
Trains the symptom -> department classifier and saves it to
ai/symptom_model.joblib (loaded by the Flask app).

Model: Bernoulli Naive Bayes. It suits this problem because every
feature is binary (symptom present = 1 / absent = 0) and it gives a
probability for each department, which we show as "confidence".

Run:  python ai/train_model.py
"""
import os

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import BernoulliNB

from symptoms import SYMPTOMS

BASE = os.path.dirname(__file__)
DATA_PATH = os.path.join(BASE, "data", "symptom_dataset.csv")
MODEL_PATH = os.path.join(BASE, "symptom_model.joblib")


def main():
    df = pd.read_csv(DATA_PATH)
    X = df[SYMPTOMS]                 # 40 binary feature columns
    y = df["department"]             # target label

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = BernoulliNB(alpha=1.0)   # alpha = Laplace smoothing
    model.fit(X_train.values, y_train)

    predictions = model.predict(X_test.values)
    print(f"Test accuracy: {accuracy_score(y_test, predictions):.2%}\n")
    print(classification_report(y_test, predictions))

    joblib.dump({"model": model, "symptoms": SYMPTOMS}, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
