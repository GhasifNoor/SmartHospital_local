-- =============================================================
-- Step 4: stored procedures for patient booking
-- Run in SQL Developer with "Run Script" (F5) so the "/" lines
-- end each PL/SQL block.
-- =============================================================

-- Books an appointment after checking business rules.
-- Errors are raised with RAISE_APPLICATION_ERROR so the Flask app
-- can show the message directly to the patient.
CREATE OR REPLACE PROCEDURE sp_book_appointment (
    p_patient_id  IN  appointments.patient_id%TYPE,
    p_doctor_id   IN  appointments.doctor_id%TYPE,
    p_appt_date   IN  DATE,
    p_time_slot   IN  appointments.time_slot%TYPE,
    p_reason      IN  appointments.reason%TYPE,
    p_appt_id     OUT appointments.appointment_id%TYPE
) AS
    v_doctor_status  doctors.status%TYPE;
    v_count          NUMBER;
BEGIN
    SELECT status INTO v_doctor_status
      FROM doctors
     WHERE doctor_id = p_doctor_id;

    IF v_doctor_status <> 'ACTIVE' THEN
        RAISE_APPLICATION_ERROR(-20010, 'This doctor is not accepting appointments right now.');
    END IF;

    -- Is the slot already taken?
    SELECT COUNT(*) INTO v_count
      FROM appointments
     WHERE doctor_id = p_doctor_id
       AND appt_date = TRUNC(p_appt_date)
       AND time_slot = p_time_slot
       AND status IN ('PENDING', 'APPROVED');

    IF v_count > 0 THEN
        RAISE_APPLICATION_ERROR(-20011, 'This time slot is already booked. Please choose another slot.');
    END IF;

    -- One active booking per patient, per doctor, per day
    SELECT COUNT(*) INTO v_count
      FROM appointments
     WHERE patient_id = p_patient_id
       AND doctor_id  = p_doctor_id
       AND appt_date  = TRUNC(p_appt_date)
       AND status IN ('PENDING', 'APPROVED');

    IF v_count > 0 THEN
        RAISE_APPLICATION_ERROR(-20012, 'You already have an appointment with this doctor on this date.');
    END IF;

    INSERT INTO appointments (ref_no, patient_id, doctor_id, appt_date, time_slot, reason, status)
    VALUES ('APT-' || LPAD(seq_appt_ref.NEXTVAL, 6, '0'),
            p_patient_id, p_doctor_id, TRUNC(p_appt_date), p_time_slot, p_reason, 'PENDING')
    RETURNING appointment_id INTO p_appt_id;

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20013, 'Doctor not found.');
END sp_book_appointment;
/

-- Cancels a patient's own upcoming appointment.
CREATE OR REPLACE PROCEDURE sp_cancel_appointment (
    p_appt_id     IN appointments.appointment_id%TYPE,
    p_patient_id  IN appointments.patient_id%TYPE
) AS
    v_status  appointments.status%TYPE;
    v_date    appointments.appt_date%TYPE;
BEGIN
    SELECT status, appt_date INTO v_status, v_date
      FROM appointments
     WHERE appointment_id = p_appt_id
       AND patient_id     = p_patient_id;

    IF v_status NOT IN ('PENDING', 'APPROVED') THEN
        RAISE_APPLICATION_ERROR(-20014, 'Only pending or approved appointments can be cancelled.');
    END IF;

    IF v_date < TRUNC(SYSDATE) THEN
        RAISE_APPLICATION_ERROR(-20015, 'Past appointments cannot be cancelled.');
    END IF;

    UPDATE appointments
       SET status = 'CANCELLED',
           admin_remarks = 'Cancelled by patient'
     WHERE appointment_id = p_appt_id;

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20016, 'Appointment not found.');
END sp_cancel_appointment;
/
