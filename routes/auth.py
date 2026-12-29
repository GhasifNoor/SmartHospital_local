"""Public pages: Home, Register, Login, Logout."""
import re
from datetime import date

import oracledb
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

import db
import models
from utils import parse_date

auth_bp = Blueprint("auth", __name__)

EMAIL_RE = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
PHONE_RE = re.compile(r"^03\d{2}-?\d{7}$")          # Pakistani mobile format


@auth_bp.route("/")
def index():
    return render_template("index.html",
                           departments=models.get_departments(),
                           stats=models.get_home_stats())


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("auth.index"))

    form = request.form
    if request.method == "POST":
        full_name = form.get("full_name", "").strip()
        email = form.get("email", "").strip().lower()
        phone = form.get("phone", "").strip()
        gender = form.get("gender")
        dob = parse_date(form.get("dob"))
        password = form.get("password", "")
        confirm = form.get("confirm_password", "")

        errors = []
        if len(full_name) < 3:
            errors.append("Full name must be at least 3 characters.")
        if not EMAIL_RE.match(email):
            errors.append("Enter a valid email address.")
        if not PHONE_RE.match(phone):
            errors.append("Phone must look like 03XX-XXXXXXX.")
        if gender not in ("MALE", "FEMALE", "OTHER"):
            errors.append("Select your gender.")
        if not dob or dob >= date.today():
            errors.append("Enter a valid date of birth.")
        if len(password) < 6:
            errors.append("Password must be at least 6 characters.")
        if password != confirm:
            errors.append("Passwords do not match.")

        if not errors:
            try:
                models.create_patient_account(full_name, email,
                                              generate_password_hash(password),
                                              phone, gender, dob)
                flash("Account created. You can log in now.", "success")
                return redirect(url_for("auth.login"))
            except oracledb.IntegrityError:
                errors.append("An account with this email already exists.")
            except oracledb.DatabaseError as e:
                errors.append(db.oracle_message(e))

        for msg in errors:
            flash(msg, "error")

    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("auth.index"))

    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = models.get_user_by_email(email)

        if not user or not check_password_hash(user["password_hash"], password):
            flash("Incorrect email or password.", "error")
        elif user["status"] == "BLOCKED":
            flash("Your account is blocked. Please contact the hospital.", "error")
        else:
            session.clear()
            session["user_id"] = user["user_id"]
            session["name"] = user["full_name"]
            session["email"] = user["email"]
            session["role"] = user["role"]
            flash(f"Welcome, {user['full_name']}!", "success")
            if user["role"] == "ADMIN":
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("user.dashboard"))

    return render_template("auth/login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("auth.login"))
