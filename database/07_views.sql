-- =============================================================
-- Step 7: views (run after 06_functions.sql)
-- =============================================================

-- Full appointment information in one place (5-table join).
CREATE OR REPLACE VIEW vw_appointment_details AS
SELECT a.appointment_id,
       a.ref_no,
       a.appt_date,
       a.time_slot,
       a.reason,
       a.status,
       a.admin_remarks,
       a.created_at,
       p.patient_id,
       u.full_name       AS patient_name,
       u.email           AS patient_email,
       u.phone           AS patient_phone,
       d.doctor_id,
       d.full_name       AS doctor_name,
       d.consultation_fee,
       d.room_no,
       dp.department_id,
       dp.name           AS department_name
  FROM appointments a
  JOIN patients    p  ON p.patient_id     = a.patient_id
  JOIN users       u  ON u.user_id        = p.user_id
  JOIN doctors     d  ON d.doctor_id      = a.doctor_id
  JOIN departments dp ON dp.department_id = d.department_id;

-- Per-doctor performance for reports (uses the PL/SQL functions).
CREATE OR REPLACE VIEW vw_doctor_performance AS
SELECT d.doctor_id,
       d.full_name                                         AS doctor_name,
       dp.name                                             AS department_name,
       d.consultation_fee,
       COUNT(a.appointment_id)                             AS total_appointments,
       SUM(CASE WHEN a.status = 'COMPLETED' THEN 1 ELSE 0 END) AS completed,
       fn_doctor_avg_rating(d.doctor_id)                   AS avg_rating,
       fn_doctor_revenue(d.doctor_id)                      AS revenue
  FROM doctors d
  JOIN departments dp      ON dp.department_id = d.department_id
  LEFT JOIN appointments a ON a.doctor_id      = d.doctor_id
 GROUP BY d.doctor_id, d.full_name, dp.name, d.consultation_fee;

-- Per-department summary for the dashboard and reports.
CREATE OR REPLACE VIEW vw_department_summary AS
SELECT dp.department_id,
       dp.name                                                     AS department_name,
       COUNT(DISTINCT d.doctor_id)                                 AS doctors,
       COUNT(a.appointment_id)                                     AS total_appointments,
       SUM(CASE WHEN a.status = 'PENDING'   THEN 1 ELSE 0 END)     AS pending,
       SUM(CASE WHEN a.status = 'COMPLETED' THEN 1 ELSE 0 END)     AS completed
  FROM departments dp
  LEFT JOIN doctors d      ON d.department_id = dp.department_id
  LEFT JOIN appointments a ON a.doctor_id     = d.doctor_id
 GROUP BY dp.department_id, dp.name;
