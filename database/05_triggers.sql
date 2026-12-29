-- =============================================================
-- Step 5: triggers (validation + automatic audit log)
-- The Flask app sets the connection's CLIENT_IDENTIFIER to the
-- logged-in user's email, so the audit rows record WHO made the change.
-- =============================================================

-- Validate appointment dates before they are saved.
CREATE OR REPLACE TRIGGER trg_appointments_bi
BEFORE INSERT ON appointments
FOR EACH ROW
BEGIN
    IF :NEW.appt_date < TRUNC(SYSDATE) THEN
        RAISE_APPLICATION_ERROR(-20001, 'Appointment date cannot be in the past.');
    END IF;

    IF :NEW.appt_date > TRUNC(SYSDATE) + 30 THEN
        RAISE_APPLICATION_ERROR(-20002, 'Appointments can only be booked up to 30 days ahead.');
    END IF;

    :NEW.appt_date  := TRUNC(:NEW.appt_date);
    :NEW.created_at := SYSDATE;
END;
/

-- Audit every change to APPOINTMENTS.
CREATE OR REPLACE TRIGGER trg_appointments_audit
AFTER INSERT OR UPDATE OR DELETE ON appointments
FOR EACH ROW
DECLARE
    v_action   VARCHAR2(10);
    v_id       NUMBER;
    v_details  VARCHAR2(400);
BEGIN
    IF INSERTING THEN
        v_action  := 'INSERT';
        v_id      := :NEW.appointment_id;
        v_details := 'Appointment ' || :NEW.ref_no || ' booked for ' ||
                     TO_CHAR(:NEW.appt_date, 'DD-Mon-YYYY') || ' ' || :NEW.time_slot;
    ELSIF UPDATING THEN
        v_action  := 'UPDATE';
        v_id      := :NEW.appointment_id;
        v_details := 'Appointment ' || :NEW.ref_no || ' status ' ||
                     :OLD.status || ' -> ' || :NEW.status;
    ELSE
        v_action  := 'DELETE';
        v_id      := :OLD.appointment_id;
        v_details := 'Appointment ' || :OLD.ref_no || ' deleted';
    END IF;

    INSERT INTO audit_log (table_name, action, record_id, changed_by, details)
    VALUES ('APPOINTMENTS', v_action, v_id,
            NVL(SYS_CONTEXT('USERENV', 'CLIENT_IDENTIFIER'), USER), v_details);
END;
/

-- Audit account creation, status changes and deletion.
CREATE OR REPLACE TRIGGER trg_users_audit
AFTER INSERT OR UPDATE OF status, full_name, phone OR DELETE ON users
FOR EACH ROW
DECLARE
    v_action   VARCHAR2(10);
    v_id       NUMBER;
    v_details  VARCHAR2(400);
BEGIN
    IF INSERTING THEN
        v_action  := 'INSERT';
        v_id      := :NEW.user_id;
        v_details := 'New ' || LOWER(:NEW.role) || ' account: ' || :NEW.email;
    ELSIF UPDATING THEN
        v_action  := 'UPDATE';
        v_id      := :NEW.user_id;
        IF :OLD.status <> :NEW.status THEN
            v_details := 'Account ' || :NEW.email || ' ' || :OLD.status || ' -> ' || :NEW.status;
        ELSE
            v_details := 'Profile updated for ' || :NEW.email;
        END IF;
    ELSE
        v_action  := 'DELETE';
        v_id      := :OLD.user_id;
        v_details := 'Account deleted: ' || :OLD.email;
    END IF;

    INSERT INTO audit_log (table_name, action, record_id, changed_by, details)
    VALUES ('USERS', v_action, v_id,
            NVL(SYS_CONTEXT('USERENV', 'CLIENT_IDENTIFIER'), USER), v_details);
END;
/
