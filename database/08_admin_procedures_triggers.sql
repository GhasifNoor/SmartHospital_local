-- =============================================================
-- Step 8: admin procedure + extra triggers
-- =============================================================

-- Admin approves / rejects / completes an appointment.
CREATE OR REPLACE PROCEDURE sp_update_appointment_status (
    p_appt_id     IN appointments.appointment_id%TYPE,
    p_new_status  IN appointments.status%TYPE,
    p_remarks     IN appointments.admin_remarks%TYPE
) AS
    v_old_status appointments.status%TYPE;
BEGIN
    SELECT status INTO v_old_status
      FROM appointments
     WHERE appointment_id = p_appt_id;

    -- Allowed transitions
    IF NOT (
          (v_old_status = 'PENDING'  AND p_new_status IN ('APPROVED', 'REJECTED'))
       OR (v_old_status = 'APPROVED' AND p_new_status IN ('COMPLETED', 'CANCELLED'))
    ) THEN
        RAISE_APPLICATION_ERROR(-20030,
            'Cannot change status from ' || v_old_status || ' to ' || p_new_status || '.');
    END IF;

    UPDATE appointments
       SET status        = p_new_status,
           admin_remarks = NVL(p_remarks, admin_remarks)
     WHERE appointment_id = p_appt_id;

EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RAISE_APPLICATION_ERROR(-20031, 'Appointment not found.');
END sp_update_appointment_status;
/

-- Feedback is only allowed for COMPLETED appointments.
CREATE OR REPLACE TRIGGER trg_feedback_bi
BEFORE INSERT ON feedback
FOR EACH ROW
DECLARE
    v_status appointments.status%TYPE;
BEGIN
    SELECT status INTO v_status
      FROM appointments
     WHERE appointment_id = :NEW.appointment_id;

    IF v_status <> 'COMPLETED' THEN
        RAISE_APPLICATION_ERROR(-20020, 'Feedback can only be given for completed appointments.');
    END IF;

    :NEW.created_at := SYSDATE;
END;
/

-- Audit changes made to doctors by the admin.
CREATE OR REPLACE TRIGGER trg_doctors_audit
AFTER INSERT OR UPDATE OR DELETE ON doctors
FOR EACH ROW
DECLARE
    v_action   VARCHAR2(10);
    v_id       NUMBER;
    v_details  VARCHAR2(400);
BEGIN
    IF INSERTING THEN
        v_action := 'INSERT'; v_id := :NEW.doctor_id;
        v_details := 'Doctor added: ' || :NEW.full_name;
    ELSIF UPDATING THEN
        v_action := 'UPDATE'; v_id := :NEW.doctor_id;
        v_details := 'Doctor updated: ' || :NEW.full_name || ' (' || :NEW.status || ')';
    ELSE
        v_action := 'DELETE'; v_id := :OLD.doctor_id;
        v_details := 'Doctor removed: ' || :OLD.full_name;
    END IF;

    INSERT INTO audit_log (table_name, action, record_id, changed_by, details)
    VALUES ('DOCTORS', v_action, v_id,
            NVL(SYS_CONTEXT('USERENV', 'CLIENT_IDENTIFIER'), USER), v_details);
END;
/
