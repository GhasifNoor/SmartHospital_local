-- =============================================================
-- Smart Hospital Appointment System
-- Step 0: create the application schema (run ONCE as SYSTEM / SYSDBA)
-- Connect to your pluggable database first, e.g. ORCLPDB:
--   ALTER SESSION SET CONTAINER = ORCLPDB;
-- =============================================================

CREATE USER hms IDENTIFIED BY hms123
  DEFAULT TABLESPACE users
  QUOTA UNLIMITED ON users;

GRANT CREATE SESSION,
      CREATE TABLE,
      CREATE VIEW,
      CREATE SEQUENCE,
      CREATE PROCEDURE,
      CREATE TRIGGER
TO hms;
