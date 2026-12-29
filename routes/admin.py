"""Admin-side pages (all routes require role = ADMIN)."""
import oracledb
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort

import db
import models
from utils import login_required, DAY_CODES, DAY_NAMES

admin_bp = Blueprint("admin", __name__)

STATUSES = ["PENDING", "APPROVED", "REJECTED", "CANCELLED", "COMPLETED"]


@admin_bp.route("/")
@admin_bp.route("/dashboard")
@login_required("ADMIN")
def dashboard():
    return render_template("admin/dashboard.html",
                           stats=models.admin_stats(),
                           recent=models.recent_appointments(),
                           by_status=models.count_by_status(),
                           departments=models.report_departments())


# ---------------------------------------------------------------------
# Module 1: User (patient) management
# ---------------------------------------------------------------------
@admin_bp.route("/patients")
@login_required("ADMIN")
def patients():
    keyword = request.args.get("q", "").strip()
    return render_template("admin/patients.html",
                           patients=models.list_patients(keyword), keyword=keyword)


@admin_bp.route("/patients/<int:user_id>/status", methods=["POST"])
@login_required("ADMIN")
def patient_status(user_id):
    status = request.form.get("status")
    if status in ("ACTIVE", "BLOCKED"):
        models.set_user_status(user_id, status)
        flash(f"Patient account set to {status}.", "success")
    return redirect(url_for("admin.patients"))


@admin_bp.route("/patients/<int:user_id>/delete", methods=["POST"])
@login_required("ADMIN")
def patient_delete(user_id):
    models.delete_patient(user_id)
    flash("Patient and their records deleted.", "success")
    return redirect(url_for("admin.patients"))


# ---------------------------------------------------------------------
# Module 2: Doctor & department management
# ---------------------------------------------------------------------
@admin_bp.route("/doctors")
@login_required("ADMIN")
def doctors():
    return render_template("admin/doctors.html", doctors=models.list_doctors_admin())


def _doctor_form_data(form):
    return {
        "full_name": form.get("full_name", "").strip(),
        "department_id": form.get("department_id", type=int),
        "qualification": form.get("qualification", "").strip(),
        "experience_years": form.get("experience_years", type=int) or 0,
        "consultation_fee": form.get("consultation_fee", type=float),
        "email": form.get("email", "").strip().lower() or None,
        "phone": form.get("phone", "").strip() or None,
        "room_no": form.get("room_no", "").strip() or None,
        "status": form.get("status", "ACTIVE"),
    }


@admin_bp.route("/doctors/new", methods=["GET", "POST"])
@admin_bp.route("/doctors/<int:doctor_id>/edit", methods=["GET", "POST"])
@login_required("ADMIN")
def doctor_form(doctor_id=None):
    doctor = models.get_doctor(doctor_id) if doctor_id else None
    if doctor_id and not doctor:
        abort(404)
    schedule = models.get_doctor_schedule(doctor_id) if doctor_id else []

    if request.method == "POST":
        data = _doctor_form_data(request.form)
        days = [d for d in request.form.getlist("days") if d in DAY_CODES]
        start, end = request.form.get("start_time"), request.form.get("end_time")

        if not data["full_name"] or not data["qualification"] or not data["department_id"]:
            flash("Name, department and qualification are required.", "error")
        elif not data["consultation_fee"] or data["consultation_fee"] <= 0:
            flash("Fee must be greater than 0.", "error")
        elif not days or not start or not end or start >= end:
            flash("Select working days and a valid start/end time.", "error")
        else:
            try:
                if doctor_id:
                    models.update_doctor(doctor_id, data)
                else:
                    doctor_id = models.create_doctor(data)
                models.save_doctor_schedule(doctor_id, days, start, end)   # commits
                flash("Doctor saved.", "success")
                return redirect(url_for("admin.doctors"))
            except oracledb.DatabaseError as e:
                db.get_connection().rollback()
                flash(db.oracle_message(e), "error")
        doctor = {**(doctor or {}), **data}
        schedule = [{"day_of_week": d, "start_time": start, "end_time": end} for d in days]

    return render_template("admin/doctor_form.html", doctor=doctor, schedule=schedule,
                           departments=models.get_departments(),
                           day_codes=DAY_CODES, day_names=DAY_NAMES)


@admin_bp.route("/doctors/<int:doctor_id>/delete", methods=["POST"])
@login_required("ADMIN")
def doctor_delete(doctor_id):
    try:
        models.delete_doctor(doctor_id)
        flash("Doctor deleted.", "success")
    except oracledb.DatabaseError as e:
        flash(db.oracle_message(e) + " Set the doctor to INACTIVE instead.", "error")
    return redirect(url_for("admin.doctors"))


@admin_bp.route("/departments", methods=["GET", "POST"])
@login_required("ADMIN")
def departments():
    if request.method == "POST":
        dept_id = request.form.get("department_id", type=int)
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip() or None
        if len(name) < 2:
            flash("Department name is required.", "error")
        else:
            try:
                if dept_id:
                    models.update_department(dept_id, name, description)
                    flash("Department updated.", "success")
                else:
                    models.create_department(name, description)
                    flash("Department added.", "success")
                return redirect(url_for("admin.departments"))
            except oracledb.DatabaseError as e:
                flash(db.oracle_message(e), "error")

    edit_id = request.args.get("edit", type=int)
    rows = models.list_departments_with_counts()
    editing = next((d for d in rows if d["department_id"] == edit_id), None)
    return render_template("admin/departments.html", departments=rows, editing=editing)


@admin_bp.route("/departments/<int:department_id>/delete", methods=["POST"])
@login_required("ADMIN")
def department_delete(department_id):
    try:
        models.delete_department(department_id)
        flash("Department deleted.", "success")
    except oracledb.DatabaseError as e:
        flash(db.oracle_message(e), "error")
    return redirect(url_for("admin.departments"))


# ---------------------------------------------------------------------
# Module 3: Appointment approvals / status updates
# ---------------------------------------------------------------------
@admin_bp.route("/appointments")
@login_required("ADMIN")
def appointments():
    status = request.args.get("status") or None
    keyword = request.args.get("q", "").strip()
    return render_template("admin/appointments.html",
                           appointments=models.list_appointments_admin(status, keyword),
                           counts=models.count_by_status(),
                           statuses=STATUSES, status=status, keyword=keyword)


@admin_bp.route("/appointments/<int:appointment_id>/status", methods=["POST"])
@login_required("ADMIN")
def appointment_status(appointment_id):
    new_status = request.form.get("status")
    remarks = request.form.get("remarks", "").strip() or None
    try:
        models.update_appointment_status(appointment_id, new_status, remarks)  # stored procedure
        flash(f"Appointment marked {new_status}.", "success")
    except oracledb.DatabaseError as e:
        flash(db.oracle_message(e), "error")
    return redirect(request.referrer or url_for("admin.appointments"))


# ---------------------------------------------------------------------
# Module 5: Feedback moderation
# ---------------------------------------------------------------------
@admin_bp.route("/feedback")
@login_required("ADMIN")
def feedback():
    status = request.args.get("status") or None
    return render_template("admin/feedback.html",
                           feedback=models.list_feedback_admin(status), status=status)


@admin_bp.route("/feedback/<int:feedback_id>", methods=["POST"])
@login_required("ADMIN")
def feedback_action(feedback_id):
    action = request.form.get("action")
    if action in ("VISIBLE", "HIDDEN"):
        models.set_feedback_status(feedback_id, action)
        flash(f"Feedback set to {action}.", "success")
    elif action == "delete":
        models.delete_feedback(feedback_id)
        flash("Feedback deleted.", "success")
    return redirect(url_for("admin.feedback"))


# ---------------------------------------------------------------------
# Module 4: Reports & analytics
# ---------------------------------------------------------------------
@admin_bp.route("/reports")
@login_required("ADMIN")
def reports():
    departments = models.report_departments()
    monthly = models.report_monthly()
    return render_template("admin/reports.html",
                           departments=departments,
                           max_dept=max([d["total_appointments"] for d in departments] + [1]),
                           monthly=monthly,
                           max_month=max([m["total"] for m in monthly] + [1]),
                           by_status=models.count_by_status(),
                           top_doctors=models.report_top_doctors())


# ---------------------------------------------------------------------
# Module 6: System logs
# ---------------------------------------------------------------------
@admin_bp.route("/logs")
@login_required("ADMIN")
def logs():
    table = request.args.get("table") or None
    return render_template("admin/logs.html", logs=models.get_audit_logs(table), table=table)
