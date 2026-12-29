"""Patient (user-side) pages."""
from datetime import date, timedelta

import oracledb
from flask import (Blueprint, render_template, request, redirect, url_for,
                   flash, session, abort, current_app)
from werkzeug.security import generate_password_hash, check_password_hash

import db
import models
from utils import login_required, parse_date, build_time_slots, DAY_NAMES
from ai.predictor import predict_department
from ai.symptoms import SYMPTOMS, label

user_bp = Blueprint("user", __name__)


def current_patient():
    patient = models.get_patient_by_user(session["user_id"])
    if not patient:
        abort(404)
    return patient


# ---------------------------------------------------------------------
# Module 6: Dashboard
# ---------------------------------------------------------------------
@user_bp.route("/dashboard")
@login_required("PATIENT")
def dashboard():
    patient = current_patient()
    pid = patient["patient_id"]
    context = {
        "patient": patient,
        "stats": models.get_patient_stats(pid),
        "upcoming": models.get_upcoming_appointments(pid),
    }
    history = models.get_symptom_history(pid, limit=1)
    context["last_check"] = history[0] if history else None
    context["feedback_due"] = len(models.get_appointments_awaiting_feedback(pid))
    return render_template("user/dashboard.html", **context)


# ---------------------------------------------------------------------
# Module 2: Profile management
# ---------------------------------------------------------------------
@user_bp.route("/profile", methods=["GET", "POST"])
@login_required("PATIENT")
def profile():
    patient = current_patient()

    if request.method == "POST" and request.form.get("action") == "profile":
        data = {
            "full_name": request.form.get("full_name", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "gender": request.form.get("gender"),
            "dob": parse_date(request.form.get("dob")),
            "blood_group": request.form.get("blood_group") or None,
            "address": request.form.get("address", "").strip() or None,
            "emergency_contact": request.form.get("emergency_contact", "").strip() or None,
        }
        if len(data["full_name"]) < 3:
            flash("Full name must be at least 3 characters.", "error")
        else:
            try:
                models.update_profile(patient["user_id"], patient["patient_id"], data)
                session["name"] = data["full_name"]
                flash("Profile updated.", "success")
                return redirect(url_for("user.profile"))
            except oracledb.DatabaseError as e:
                flash(db.oracle_message(e), "error")

    elif request.method == "POST" and request.form.get("action") == "password":
        current = request.form.get("current_password", "")
        new = request.form.get("new_password", "")
        if not check_password_hash(models.get_password_hash(patient["user_id"]), current):
            flash("Current password is wrong.", "error")
        elif len(new) < 6:
            flash("New password must be at least 6 characters.", "error")
        else:
            models.change_password(patient["user_id"], generate_password_hash(new))
            flash("Password changed.", "success")
            return redirect(url_for("user.profile"))

    return render_template("user/profile.html", patient=patient,
                           blood_groups=["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])


# ---------------------------------------------------------------------
# Module 3: Search / browse doctors
# ---------------------------------------------------------------------
@user_bp.route("/doctors")
@login_required("PATIENT")
def doctors():
    keyword = request.args.get("q", "").strip()
    department_id = request.args.get("department", type=int)
    return render_template("user/doctors.html",
                           doctors=models.search_doctors(keyword, department_id),
                           departments=models.get_departments(),
                           keyword=keyword, department_id=department_id)


@user_bp.route("/doctors/<int:doctor_id>")
@login_required("PATIENT")
def doctor_detail(doctor_id):
    doctor = models.get_doctor(doctor_id)
    if not doctor:
        abort(404)
    context = {"doctor": doctor,
               "schedule": models.get_doctor_schedule(doctor_id),
               "day_names": DAY_NAMES}
    context["rating"] = models.get_doctor_rating(doctor_id)
    context["reviews"] = models.get_doctor_reviews(doctor_id)
    return render_template("user/doctor_detail.html", **context)


# ---------------------------------------------------------------------
# Module 4: Appointment booking
# ---------------------------------------------------------------------
@user_bp.route("/doctors/<int:doctor_id>/book", methods=["GET", "POST"])
@login_required("PATIENT")
def book(doctor_id):
    doctor = models.get_doctor(doctor_id)
    if not doctor or doctor["status"] != "ACTIVE":
        abort(404)
    patient = current_patient()
    schedule = models.get_doctor_schedule(doctor_id)
    today = date.today()
    last_day = today + timedelta(days=current_app.config["BOOKING_DAYS_AHEAD"])

    if request.method == "POST":
        appt_date = parse_date(request.form.get("date"))
        slot = request.form.get("slot")
        reason = request.form.get("reason", "").strip()[:300]

        if not appt_date or not (today <= appt_date <= last_day):
            flash("Choose a date within the next 30 days.", "error")
        elif not slot:
            flash("Choose a time slot.", "error")
        else:
            try:
                models.book_appointment(patient["patient_id"], doctor_id, appt_date, slot, reason)
                flash("Appointment requested. It will show as APPROVED once the hospital confirms it.",
                      "success")
                return redirect(url_for("user.appointments"))
            except oracledb.DatabaseError as e:
                flash(db.oracle_message(e), "error")       # message from RAISE_APPLICATION_ERROR

    selected_date = parse_date(request.values.get("date"))
    slots = []
    if selected_date and today <= selected_date <= last_day:
        booked = models.get_booked_slots(doctor_id, selected_date)
        slots = build_time_slots(schedule, selected_date, booked,
                                 current_app.config["SLOT_MINUTES"])

    return render_template("user/book.html", doctor=doctor, schedule=schedule,
                           day_names=DAY_NAMES, selected_date=selected_date, slots=slots,
                           min_date=today.isoformat(), max_date=last_day.isoformat())


@user_bp.route("/appointments")
@login_required("PATIENT")
def appointments():
    patient = current_patient()
    status = request.args.get("status") or None
    return render_template("user/appointments.html",
                           appointments=models.get_patient_appointments(patient["patient_id"], status),
                           status=status, today=date.today())


@user_bp.route("/appointments/<int:appointment_id>/cancel", methods=["POST"])
@login_required("PATIENT")
def cancel(appointment_id):
    patient = current_patient()
    try:
        models.cancel_appointment(appointment_id, patient["patient_id"])
        flash("Appointment cancelled.", "success")
    except oracledb.DatabaseError as e:
        flash(db.oracle_message(e), "error")
    return redirect(url_for("user.appointments"))


# ---------------------------------------------------------------------
# Module 5: AI symptom checker
# ---------------------------------------------------------------------
@user_bp.route("/symptom-checker", methods=["GET", "POST"])
@login_required("PATIENT")
def symptom_checker():
    patient = current_patient()
    selected, results, doctors_list = [], None, []

    if request.method == "POST":
        selected = [s for s in request.form.getlist("symptoms") if s in SYMPTOMS]
        if len(selected) < 2:
            flash("Select at least two symptoms for a useful prediction.", "warning")
        else:
            results = predict_department(selected)
            best = results[0]
            models.save_symptom_check(patient["patient_id"],
                                      ", ".join(label(s) for s in selected),
                                      best["department"], best["confidence"])
            department = models.get_department_by_name(best["department"])
            if department:
                doctors_list = models.search_doctors(department_id=department["department_id"])

    return render_template("user/symptom_checker.html",
                           symptoms=[(s, label(s)) for s in SYMPTOMS],
                           selected=selected, results=results, doctors=doctors_list,
                           history=models.get_symptom_history(patient["patient_id"]))


# ---------------------------------------------------------------------
# Module 6 (part 2): Feedback
# ---------------------------------------------------------------------
@user_bp.route("/feedback", methods=["GET", "POST"])
@login_required("PATIENT")
def feedback():
    patient = current_patient()

    if request.method == "POST":
        appointment_id = request.form.get("appointment_id", type=int)
        rating = request.form.get("rating", type=int)
        comments = request.form.get("comments", "").strip()[:500]
        if not appointment_id or rating not in range(1, 6):
            flash("Choose an appointment and a rating from 1 to 5.", "error")
        else:
            try:
                if models.add_feedback(appointment_id, patient["patient_id"], rating, comments):
                    flash("Thank you for your feedback!", "success")
                else:
                    flash("Appointment not found.", "error")
                return redirect(url_for("user.feedback"))
            except oracledb.DatabaseError as e:
                flash(db.oracle_message(e), "error")

    return render_template("user/feedback.html",
                           pending=models.get_appointments_awaiting_feedback(patient["patient_id"]),
                           given=models.get_patient_feedback(patient["patient_id"]))
