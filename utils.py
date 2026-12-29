from datetime import datetime, date, timedelta
from functools import wraps

from flask import session, redirect, url_for, flash

DAY_CODES = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
DAY_NAMES = {"MON": "Monday", "TUE": "Tuesday", "WED": "Wednesday", "THU": "Thursday",
             "FRI": "Friday", "SAT": "Saturday", "SUN": "Sunday"}


def login_required(role=None):
    """Protect a route. role='PATIENT' or 'ADMIN' also checks the user's role."""
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in first.", "warning")
                return redirect(url_for("auth.login"))
            if role and session.get("role") != role:
                flash("You do not have access to that page.", "error")
                return redirect(url_for("auth.index"))
            return view(*args, **kwargs)
        return wrapped
    return decorator


def parse_date(value):
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def build_time_slots(schedule, on_date, booked, slot_minutes=30):
    """
    Return a list of {'time': 'HH:MM', 'free': bool} for one date,
    based on the doctor's weekly schedule and already-booked slots.
    """
    day_code = DAY_CODES[on_date.weekday()]
    today_row = next((s for s in schedule if s["day_of_week"] == day_code), None)
    if not today_row:
        return []

    start = datetime.combine(on_date, datetime.strptime(today_row["start_time"], "%H:%M").time())
    end = datetime.combine(on_date, datetime.strptime(today_row["end_time"], "%H:%M").time())
    now = datetime.now()

    slots = []
    current = start
    while current + timedelta(minutes=slot_minutes) <= end:
        label = current.strftime("%H:%M")
        in_past = on_date == date.today() and current <= now
        slots.append({"time": label, "free": label not in booked and not in_past})
        current += timedelta(minutes=slot_minutes)
    return slots
