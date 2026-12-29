# Smart Hospital Appointment System

A web app where patients find doctors, book appointments and leave feedback, and
admins manage doctors, departments, appointments and reports. An **AI Symptom
Checker** suggests which department to visit from the symptoms you select.
It is a course project and does not give a medical diagnosis.

## Tech stack
- Python, Flask, Gunicorn
- Oracle Database (tables, views, PL/SQL procedures, functions, triggers)
- AI: Bernoulli Naive Bayes (scikit-learn), trained on a generated (synthetic)
  dataset of 40 symptoms and 8 departments

## Run locally
1. Create an Oracle Autonomous Database and put its wallet files in `wallet/`.
2. Copy `.env.example` to `.env` and fill it in.
3. `pip install -r requirements.txt`
4. `python setup_database.py` (first time only)
5. `python app.py`, then open http://127.0.0.1:5000

## Deploy (Render)
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn "app:create_app()"`
- Secret files: `ewallet.pem`, `tnsnames.ora`
- Environment: `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`,
  `ORACLE_WALLET_PASSWORD`, `ORACLE_WALLET_DIR=/etc/secrets`, `SECRET_KEY`,
  `TZ=Asia/Karachi`

## Demo account
Patient: `patient@hms.com` / `patient123`
