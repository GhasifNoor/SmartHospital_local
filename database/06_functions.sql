-- =============================================================
-- Step 6: functions (used in admin pages, reports and views)
-- =============================================================

-- Average rating of a doctor from VISIBLE feedback (0 if none).
CREATE OR REPLACE FUNCTION fn_doctor_avg_rating (
    p_doctor_id IN doctors.doctor_id%TYPE
) RETURN NUMBER AS
    v_avg NUMBER;
BEGIN
    SELECT ROUND(AVG(f.rating), 1)
      INTO v_avg
      FROM feedback f
      JOIN appointments a ON a.appointment_id = f.appointment_id
     WHERE a.doctor_id = p_doctor_id
       AND f.status = 'VISIBLE';

    RETURN NVL(v_avg, 0);
END fn_doctor_avg_rating;
/

-- Number of completed visits of a patient.
CREATE OR REPLACE FUNCTION fn_patient_visit_count (
    p_patient_id IN patients.patient_id%TYPE
) RETURN NUMBER AS
    v_count NUMBER;
BEGIN
    SELECT COUNT(*)
      INTO v_count
      FROM appointments
     WHERE patient_id = p_patient_id
       AND status = 'COMPLETED';

    RETURN v_count;
END fn_patient_visit_count;
/

-- Revenue of a doctor = completed appointments x consultation fee.
CREATE OR REPLACE FUNCTION fn_doctor_revenue (
    p_doctor_id IN doctors.doctor_id%TYPE
) RETURN NUMBER AS
    v_total NUMBER;
BEGIN
    SELECT COUNT(a.appointment_id) * MAX(d.consultation_fee)
      INTO v_total
      FROM doctors d
      LEFT JOIN appointments a
             ON a.doctor_id = d.doctor_id
            AND a.status = 'COMPLETED'
     WHERE d.doctor_id = p_doctor_id;

    RETURN NVL(v_total, 0);
END fn_doctor_revenue;
/
