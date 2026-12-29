"""
Data-access layer. Every SQL statement of the application is in this file,
so routes only call functions like models.get_doctor(5).
"""
import oracledb

import db


# =====================================================================
# Users & authentication
# =====================================================================
def get_user_by_email(email):
    return db.fetch_one(
        """SELECT user_id, full_name, email, password_hash, phone, role, status
             FROM users
            WHERE LOWER(email) = LOWER(:email)""",
        {"email": email},
    )


def create_patient_account(full_name, email, password_hash, phone, gender, dob):
    """Insert into USERS and PATIENTS as one transaction."""
    conn = db.get_connection()
    try:
        with conn.cursor() as cur:
            new_id = cur.var(oracledb.NUMBER)
            cur.execute(
                """INSERT INTO users (full_name, email, password_hash, phone, role)
                   VALUES (:full_name, :email, :password_hash, :phone, 'PATIENT')
                   RETURNING user_id INTO :new_id""",
                {"full_name": full_name, "email": email, "password_hash": password_hash,
                 "phone": phone, "new_id": new_id},
            )
            user_id = int(new_id.getvalue()[0])
            cur.execute(
                """INSERT INTO patients (user_id, gender, date_of_birth)
                   VALUES (:user_id, :gender, :dob)""",
                {"user_id": user_id, "gender": gender, "dob": dob},
            )
        conn.commit()
        return user_id
    except oracledb.DatabaseError:
        conn.rollback()
        raise


def get_patient_by_user(user_id):
    return db.fetch_one(
        """SELECT u.user_id, u.full_name, u.email, u.phone, u.created_at,
                  p.patient_id, p.gender, p.date_of_birth, p.blood_group,
                  p.address, p.emergency_contact
             FROM users u
             JOIN patients p ON p.user_id = u.user_id
            WHERE u.user_id = :user_id""",
        {"user_id": user_id},
    )


# =====================================================================
# Home page
# =====================================================================
def get_departments():
    return db.fetch_all(
        "SELECT department_id, name, description FROM departments ORDER BY name"
    )


def get_home_stats():
    return db.fetch_one(
        """SELECT (SELECT COUNT(*) FROM doctors WHERE status = 'ACTIVE') AS doctors,
                  (SELECT COUNT(*) FROM departments)                     AS departments,
                  (SELECT COUNT(*) FROM patients)                        AS patients
             FROM dual"""
    )


# =====================================================================
# Profile
# =====================================================================
def update_profile(user_id, patient_id, data):
    conn = db.get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE users SET full_name = :full_name, phone = :phone WHERE user_id = :user_id",
                {"full_name": data["full_name"], "phone": data["phone"], "user_id": user_id},
            )
            cur.execute(
                """UPDATE patients
                      SET gender = :gender, date_of_birth = :dob, blood_group = :blood_group,
                          address = :address, emergency_contact = :emergency_contact
                    WHERE patient_id = :patient_id""",
                {"gender": data["gender"], "dob": data["dob"], "blood_group": data["blood_group"],
                 "address": data["address"], "emergency_contact": data["emergency_contact"],
                 "patient_id": patient_id},
            )
        conn.commit()
    except oracledb.DatabaseError:
        conn.rollback()
        raise


def get_password_hash(user_id):
    return db.fetch_value("SELECT password_hash FROM users WHERE user_id = :id", {"id": user_id})


def change_password(user_id, password_hash):
    db.execute("UPDATE users SET password_hash = :h WHERE user_id = :id",
               {"h": password_hash, "id": user_id})


# =====================================================================
# Doctors (search, details, schedule)
# =====================================================================
def search_doctors(keyword=None, department_id=None):
    sql = """SELECT d.doctor_id, d.full_name, d.qualification, d.experience_years,
                    d.consultation_fee, d.room_no, dp.department_id, dp.name AS department_name
               FROM doctors d
               JOIN departments dp ON dp.department_id = d.department_id
              WHERE d.status = 'ACTIVE'"""
    params = {}
    if keyword:
        sql += """ AND (LOWER(d.full_name) LIKE :kw
                    OR LOWER(dp.name) LIKE :kw
                    OR LOWER(d.qualification) LIKE :kw)"""
        params["kw"] = f"%{keyword.lower()}%"
    if department_id:
        sql += " AND d.department_id = :dept"
        params["dept"] = department_id
    sql += " ORDER BY dp.name, d.full_name"
    return db.fetch_all(sql, params)


def get_doctor(doctor_id):
    return db.fetch_one(
        """SELECT d.doctor_id, d.full_name, d.qualification, d.experience_years,
                  d.consultation_fee, d.email, d.phone, d.room_no, d.status,
                  dp.department_id, dp.name AS department_name, dp.description AS department_description
             FROM doctors d
             JOIN departments dp ON dp.department_id = d.department_id
            WHERE d.doctor_id = :id""",
        {"id": doctor_id},
    )


def get_doctor_schedule(doctor_id):
    return db.fetch_all(
        """SELECT day_of_week, start_time, end_time
             FROM doctor_schedules
            WHERE doctor_id = :id
            ORDER BY CASE day_of_week WHEN 'MON' THEN 1 WHEN 'TUE' THEN 2 WHEN 'WED' THEN 3
                                      WHEN 'THU' THEN 4 WHEN 'FRI' THEN 5 WHEN 'SAT' THEN 6
                                      ELSE 7 END""",
        {"id": doctor_id},
    )


# =====================================================================
# Appointments (patient side)
# =====================================================================
def get_booked_slots(doctor_id, appt_date):
    rows = db.fetch_all(
        """SELECT time_slot FROM appointments
            WHERE doctor_id = :doctor_id
              AND appt_date = :appt_date
              AND status IN ('PENDING', 'APPROVED')""",
        {"doctor_id": doctor_id, "appt_date": appt_date},
    )
    return {r["time_slot"] for r in rows}


def book_appointment(patient_id, doctor_id, appt_date, time_slot, reason):
    """Calls stored procedure SP_BOOK_APPOINTMENT; returns the new appointment id."""
    return db.call_procedure_out_id(
        "sp_book_appointment", [patient_id, doctor_id, appt_date, time_slot, reason]
    )


def cancel_appointment(appointment_id, patient_id):
    db.call_procedure("sp_cancel_appointment", [appointment_id, patient_id])


def get_patient_appointments(patient_id, status=None):
    sql = """SELECT a.appointment_id, a.ref_no, a.appt_date, a.time_slot, a.reason,
                    a.status, a.admin_remarks, d.full_name AS doctor_name, d.room_no,
                    d.consultation_fee, dp.name AS department_name
               FROM appointments a
               JOIN doctors d      ON d.doctor_id = a.doctor_id
               JOIN departments dp ON dp.department_id = d.department_id
              WHERE a.patient_id = :patient_id"""
    params = {"patient_id": patient_id}
    if status:
        sql += " AND a.status = :status"
        params["status"] = status
    sql += " ORDER BY a.appt_date DESC, a.time_slot DESC"
    return db.fetch_all(sql, params)


def get_upcoming_appointments(patient_id, limit=3):
    return db.fetch_all(
        """SELECT a.ref_no, a.appt_date, a.time_slot, a.status,
                  d.full_name AS doctor_name, d.room_no, dp.name AS department_name
             FROM appointments a
             JOIN doctors d      ON d.doctor_id = a.doctor_id
             JOIN departments dp ON dp.department_id = d.department_id
            WHERE a.patient_id = :patient_id
              AND a.appt_date >= TRUNC(SYSDATE)
              AND a.status IN ('PENDING', 'APPROVED')
            ORDER BY a.appt_date, a.time_slot
            FETCH FIRST :lim ROWS ONLY""",
        {"patient_id": patient_id, "lim": limit},
    )


def get_patient_stats(patient_id):
    return db.fetch_one(
        """SELECT COUNT(*) AS total,
                  NVL(SUM(CASE WHEN status = 'PENDING'   THEN 1 ELSE 0 END), 0) AS pending,
                  NVL(SUM(CASE WHEN status = 'APPROVED'  THEN 1 ELSE 0 END), 0) AS approved,
                  NVL(SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END), 0) AS completed
             FROM appointments
            WHERE patient_id = :patient_id""",
        {"patient_id": patient_id},
    )


# =====================================================================
# AI symptom checker
# =====================================================================
def save_symptom_check(patient_id, symptoms_text, department, confidence):
    db.execute(
        """INSERT INTO symptom_checks (patient_id, symptoms, predicted_department, confidence)
           VALUES (:patient_id, :symptoms, :department, :confidence)""",
        {"patient_id": patient_id, "symptoms": symptoms_text,
         "department": department, "confidence": confidence},
    )


def get_symptom_history(patient_id, limit=5):
    return db.fetch_all(
        """SELECT symptoms, predicted_department, confidence, created_at
             FROM symptom_checks
            WHERE patient_id = :patient_id
            ORDER BY created_at DESC
            FETCH FIRST :lim ROWS ONLY""",
        {"patient_id": patient_id, "lim": limit},
    )


def get_department_by_name(name):
    return db.fetch_one(
        "SELECT department_id, name, description FROM departments WHERE name = :name",
        {"name": name},
    )


# =====================================================================
# Feedback (patient side)
# =====================================================================
def get_appointments_awaiting_feedback(patient_id):
    """Completed appointments that have no feedback yet (LEFT JOIN ... IS NULL)."""
    return db.fetch_all(
        """SELECT a.appointment_id, a.ref_no, a.appt_date, d.full_name AS doctor_name,
                  dp.name AS department_name
             FROM appointments a
             JOIN doctors d      ON d.doctor_id = a.doctor_id
             JOIN departments dp ON dp.department_id = d.department_id
             LEFT JOIN feedback f ON f.appointment_id = a.appointment_id
            WHERE a.patient_id = :patient_id
              AND a.status = 'COMPLETED'
              AND f.feedback_id IS NULL
            ORDER BY a.appt_date DESC""",
        {"patient_id": patient_id},
    )


def add_feedback(appointment_id, patient_id, rating, comments):
    # The sub-query makes sure the appointment belongs to this patient
    return db.execute(
        """INSERT INTO feedback (appointment_id, rating, comments)
           SELECT appointment_id, :rating, :comments
             FROM appointments
            WHERE appointment_id = :appointment_id
              AND patient_id = :patient_id""",
        {"rating": rating, "comments": comments,
         "appointment_id": appointment_id, "patient_id": patient_id},
    )


def get_patient_feedback(patient_id):
    return db.fetch_all(
        """SELECT f.rating, f.comments, f.created_at, a.ref_no, d.full_name AS doctor_name
             FROM feedback f
             JOIN appointments a ON a.appointment_id = f.appointment_id
             JOIN doctors d      ON d.doctor_id = a.doctor_id
            WHERE a.patient_id = :patient_id
            ORDER BY f.created_at DESC""",
        {"patient_id": patient_id},
    )


def get_doctor_rating(doctor_id):
    """Calls PL/SQL function FN_DOCTOR_AVG_RATING."""
    return db.call_function("fn_doctor_avg_rating", oracledb.NUMBER, [doctor_id])


def get_doctor_reviews(doctor_id, limit=5):
    return db.fetch_all(
        """SELECT f.rating, f.comments, f.created_at, u.full_name AS patient_name
             FROM feedback f
             JOIN appointments a ON a.appointment_id = f.appointment_id
             JOIN patients p     ON p.patient_id = a.patient_id
             JOIN users u        ON u.user_id = p.user_id
            WHERE a.doctor_id = :doctor_id
              AND f.status = 'VISIBLE'
            ORDER BY f.created_at DESC
            FETCH FIRST :lim ROWS ONLY""",
        {"doctor_id": doctor_id, "lim": limit},
    )


# =====================================================================
# Admin: dashboard
# =====================================================================
def admin_stats():
    return db.fetch_one(
        """SELECT (SELECT COUNT(*) FROM patients)                                    AS patients,
                  (SELECT COUNT(*) FROM doctors WHERE status = 'ACTIVE')             AS doctors,
                  (SELECT COUNT(*) FROM departments)                                 AS departments,
                  (SELECT COUNT(*) FROM appointments WHERE status = 'PENDING')       AS pending,
                  (SELECT COUNT(*) FROM appointments WHERE appt_date = TRUNC(SYSDATE)
                                                       AND status = 'APPROVED')      AS today,
                  (SELECT NVL(SUM(consultation_fee), 0) FROM vw_appointment_details
                    WHERE status = 'COMPLETED')                                      AS revenue
             FROM dual"""
    )


def recent_appointments(limit=6):
    return db.fetch_all(
        """SELECT appointment_id, ref_no, appt_date, time_slot, status,
                  patient_name, doctor_name, department_name
             FROM vw_appointment_details
            ORDER BY created_at DESC
            FETCH FIRST :lim ROWS ONLY""",
        {"lim": limit},
    )


# =====================================================================
# Admin: patients
# =====================================================================
def list_patients(keyword=None):
    sql = """SELECT u.user_id, u.full_name, u.email, u.phone, u.status, u.created_at,
                    p.patient_id, p.gender, p.blood_group,
                    fn_patient_visit_count(p.patient_id) AS visits
               FROM users u
               JOIN patients p ON p.user_id = u.user_id"""
    params = {}
    if keyword:
        sql += " WHERE LOWER(u.full_name) LIKE :kw OR LOWER(u.email) LIKE :kw OR u.phone LIKE :kw"
        params["kw"] = f"%{keyword.lower()}%"
    sql += " ORDER BY u.created_at DESC"
    return db.fetch_all(sql, params)


def set_user_status(user_id, status):
    db.execute("UPDATE users SET status = :s WHERE user_id = :id AND role = 'PATIENT'",
               {"s": status, "id": user_id})


def delete_patient(user_id):
    # ON DELETE CASCADE removes the patient row, appointments and feedback
    db.execute("DELETE FROM users WHERE user_id = :id AND role = 'PATIENT'", {"id": user_id})


# =====================================================================
# Admin: doctors
# =====================================================================
def list_doctors_admin():
    return db.fetch_all(
        """SELECT d.doctor_id, d.full_name, d.qualification, d.experience_years,
                  d.consultation_fee, d.room_no, d.status, dp.name AS department_name,
                  fn_doctor_avg_rating(d.doctor_id) AS rating,
                  (SELECT COUNT(*) FROM doctor_schedules s WHERE s.doctor_id = d.doctor_id) AS days
             FROM doctors d
             JOIN departments dp ON dp.department_id = d.department_id
            ORDER BY dp.name, d.full_name"""
    )


def create_doctor(data):
    conn = db.get_connection()
    with conn.cursor() as cur:
        new_id = cur.var(oracledb.NUMBER)
        cur.execute(
            """INSERT INTO doctors (full_name, department_id, qualification, experience_years,
                                    consultation_fee, email, phone, room_no, status)
               VALUES (:full_name, :department_id, :qualification, :experience_years,
                       :consultation_fee, :email, :phone, :room_no, :status)
               RETURNING doctor_id INTO :new_id""",
            {**data, "new_id": new_id},
        )
        doctor_id = int(new_id.getvalue()[0])
    return doctor_id          # caller commits after saving the schedule


def update_doctor(doctor_id, data):
    db.execute(
        """UPDATE doctors
              SET full_name = :full_name, department_id = :department_id,
                  qualification = :qualification, experience_years = :experience_years,
                  consultation_fee = :consultation_fee, email = :email, phone = :phone,
                  room_no = :room_no, status = :status
            WHERE doctor_id = :doctor_id""",
        {**data, "doctor_id": doctor_id}, commit=False,
    )


def save_doctor_schedule(doctor_id, days, start_time, end_time):
    """Replace the weekly schedule, then commit the whole doctor form."""
    conn = db.get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM doctor_schedules WHERE doctor_id = :id", {"id": doctor_id})
            cur.executemany(
                """INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time)
                   VALUES (:1, :2, :3, :4)""",
                [(doctor_id, d, start_time, end_time) for d in days],
            )
        conn.commit()
    except oracledb.DatabaseError:
        conn.rollback()
        raise


def delete_doctor(doctor_id):
    # Fails with ORA-02292 if the doctor has appointments (FK protects history)
    db.execute("DELETE FROM doctors WHERE doctor_id = :id", {"id": doctor_id})


# =====================================================================
# Admin: departments
# =====================================================================
def list_departments_with_counts():
    return db.fetch_all(
        """SELECT department_id, department_name AS name, doctors, total_appointments,
                  (SELECT description FROM departments x
                    WHERE x.department_id = s.department_id) AS description
             FROM vw_department_summary s
            ORDER BY department_name"""
    )


def create_department(name, description):
    db.execute("INSERT INTO departments (name, description) VALUES (:n, :d)",
               {"n": name, "d": description})


def update_department(department_id, name, description):
    db.execute("UPDATE departments SET name = :n, description = :d WHERE department_id = :id",
               {"n": name, "d": description, "id": department_id})


def delete_department(department_id):
    db.execute("DELETE FROM departments WHERE department_id = :id", {"id": department_id})


# =====================================================================
# Admin: appointments
# =====================================================================
def list_appointments_admin(status=None, keyword=None):
    sql = "SELECT * FROM vw_appointment_details WHERE 1 = 1"
    params = {}
    if status:
        sql += " AND status = :status"
        params["status"] = status
    if keyword:
        sql += """ AND (LOWER(patient_name) LIKE :kw OR LOWER(doctor_name) LIKE :kw
                    OR LOWER(ref_no) LIKE :kw)"""
        params["kw"] = f"%{keyword.lower()}%"
    sql += " ORDER BY appt_date DESC, time_slot"
    return db.fetch_all(sql, params)


def count_by_status():
    rows = db.fetch_all("SELECT status, COUNT(*) AS total FROM appointments GROUP BY status")
    return {r["status"]: r["total"] for r in rows}


def update_appointment_status(appointment_id, new_status, remarks):
    db.call_procedure("sp_update_appointment_status", [appointment_id, new_status, remarks])


# =====================================================================
# Admin: feedback moderation
# =====================================================================
def list_feedback_admin(status=None):
    sql = """SELECT f.feedback_id, f.rating, f.comments, f.status, f.created_at,
                    v.ref_no, v.patient_name, v.doctor_name, v.department_name
               FROM feedback f
               JOIN vw_appointment_details v ON v.appointment_id = f.appointment_id"""
    params = {}
    if status:
        sql += " WHERE f.status = :status"
        params["status"] = status
    sql += " ORDER BY f.created_at DESC"
    return db.fetch_all(sql, params)


def set_feedback_status(feedback_id, status):
    db.execute("UPDATE feedback SET status = :s WHERE feedback_id = :id",
               {"s": status, "id": feedback_id})


def delete_feedback(feedback_id):
    db.execute("DELETE FROM feedback WHERE feedback_id = :id", {"id": feedback_id})


# =====================================================================
# Admin: reports
# =====================================================================
def report_departments():
    return db.fetch_all(
        "SELECT * FROM vw_department_summary ORDER BY total_appointments DESC, department_name"
    )


def report_monthly(months=6):
    return db.fetch_all(
        """SELECT TO_CHAR(TRUNC(appt_date, 'MM'), 'Mon YYYY') AS month,
                  COUNT(*) AS total,
                  SUM(CASE WHEN status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed
             FROM appointments
            WHERE appt_date >= ADD_MONTHS(TRUNC(SYSDATE, 'MM'), -(:m - 1))
            GROUP BY TRUNC(appt_date, 'MM')
            ORDER BY TRUNC(appt_date, 'MM')""",
        {"m": months},
    )


def report_top_doctors(limit=5):
    return db.fetch_all(
        """SELECT doctor_name, department_name, total_appointments, completed, avg_rating, revenue
             FROM vw_doctor_performance
            ORDER BY revenue DESC, avg_rating DESC
            FETCH FIRST :lim ROWS ONLY""",
        {"lim": limit},
    )


# =====================================================================
# Admin: audit log
# =====================================================================
def get_audit_logs(table_name=None, limit=100):
    sql = """SELECT log_id, table_name, action, record_id, changed_by, details, log_time
               FROM audit_log"""
    params = {"lim": limit}
    if table_name:
        sql += " WHERE table_name = :t"
        params["t"] = table_name
    sql += " ORDER BY log_time DESC FETCH FIRST :lim ROWS ONLY"
    return db.fetch_all(sql, params)
