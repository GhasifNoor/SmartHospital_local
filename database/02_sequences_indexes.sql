-- =============================================================
-- Step 2: sequence and indexes
-- =============================================================

-- Used by SP_BOOK_APPOINTMENT to build reference numbers like APT-000123
CREATE SEQUENCE seq_appt_ref START WITH 1 INCREMENT BY 1 NOCACHE;

-- Indexes on foreign keys (faster joins and searches)
CREATE INDEX ix_doctors_dept        ON doctors (department_id);
CREATE INDEX ix_appointments_pat    ON appointments (patient_id);
CREATE INDEX ix_appointments_doc    ON appointments (doctor_id, appt_date);
CREATE INDEX ix_symptom_checks_pat  ON symptom_checks (patient_id);

-- Function-based UNIQUE index: one doctor cannot have two active
-- bookings in the same date + time slot. Cancelled/rejected rows
-- produce NULL keys, which Oracle does not index, so those slots
-- can be booked again.
CREATE UNIQUE INDEX ux_appointments_slot ON appointments (
    CASE WHEN status IN ('PENDING', 'APPROVED', 'COMPLETED') THEN doctor_id END,
    CASE WHEN status IN ('PENDING', 'APPROVED', 'COMPLETED') THEN appt_date END,
    CASE WHEN status IN ('PENDING', 'APPROVED', 'COMPLETED') THEN time_slot END
);
