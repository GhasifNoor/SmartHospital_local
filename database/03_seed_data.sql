-- =============================================================
-- Step 3: sample data (departments, doctors, schedules, accounts)
-- Login accounts created here:
--   Admin   : admin@hms.com    / admin123
--   Patient : patient@hms.com  / patient123
-- Passwords are stored as Werkzeug PBKDF2 hashes, never plain text.
-- =============================================================

-- Departments
INSERT INTO departments (name, description) VALUES ('Cardiology', 'Heart and blood vessel problems: chest pain, high blood pressure, palpitations.');
INSERT INTO departments (name, description) VALUES ('Neurology', 'Brain and nerve disorders: migraine, seizures, numbness, dizziness.');
INSERT INTO departments (name, description) VALUES ('Dermatology', 'Skin, hair and nail conditions: rashes, acne, allergies, infections.');
INSERT INTO departments (name, description) VALUES ('Orthopedics', 'Bones, joints and muscles: fractures, back pain, arthritis, sports injuries.');
INSERT INTO departments (name, description) VALUES ('Gastroenterology', 'Stomach, liver and digestive system: acidity, abdominal pain, diarrhea.');
INSERT INTO departments (name, description) VALUES ('ENT', 'Ear, nose and throat: sore throat, sinus, ear pain, hearing problems.');
INSERT INTO departments (name, description) VALUES ('Pulmonology', 'Lungs and breathing: asthma, chronic cough, shortness of breath.');
INSERT INTO departments (name, description) VALUES ('General Medicine', 'First point of contact for fever, flu, fatigue and general check-ups.');

-- Doctors
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Ayesha Siddiqui', (SELECT department_id FROM departments WHERE name = 'Cardiology'), 'MBBS, FCPS (Cardiology)', 14, 3000, 'ayesha.siddiqui@hms.com', '0300-5500001', 'C-101');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Imran Qureshi', (SELECT department_id FROM departments WHERE name = 'Cardiology'), 'MBBS, MD (Cardiology)', 9, 2500, 'imran.qureshi@hms.com', '0300-5500002', 'C-102');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Sana Memon', (SELECT department_id FROM departments WHERE name = 'Neurology'), 'MBBS, FCPS (Neurology)', 11, 2800, 'sana.memon@hms.com', '0300-5500003', 'N-201');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Faisal Shaikh', (SELECT department_id FROM departments WHERE name = 'Neurology'), 'MBBS, MRCP (UK)', 7, 2500, 'faisal.shaikh@hms.com', '0300-5500004', 'N-202');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Hira Baloch', (SELECT department_id FROM departments WHERE name = 'Dermatology'), 'MBBS, FCPS (Dermatology)', 8, 2000, 'hira.baloch@hms.com', '0300-5500005', 'D-105');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Usman Abbasi', (SELECT department_id FROM departments WHERE name = 'Dermatology'), 'MBBS, Diploma in Dermatology', 5, 1500, 'usman.abbasi@hms.com', '0300-5500006', 'D-106');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Kamran Soomro', (SELECT department_id FROM departments WHERE name = 'Orthopedics'), 'MBBS, FCPS (Orthopedic Surgery)', 16, 3000, 'kamran.soomro@hms.com', '0300-5500007', 'O-301');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Rabia Jatoi', (SELECT department_id FROM departments WHERE name = 'Orthopedics'), 'MBBS, MS (Orthopedics)', 6, 2200, 'rabia.jatoi@hms.com', '0300-5500008', 'O-302');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Bilal Chandio', (SELECT department_id FROM departments WHERE name = 'Gastroenterology'), 'MBBS, FCPS (Gastroenterology)', 12, 2700, 'bilal.chandio@hms.com', '0300-5500009', 'G-110');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Mehwish Lakho', (SELECT department_id FROM departments WHERE name = 'Gastroenterology'), 'MBBS, MD (Medicine)', 4, 1800, 'mehwish.lakho@hms.com', '0300-5500010', 'G-111');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Tariq Mahar', (SELECT department_id FROM departments WHERE name = 'ENT'), 'MBBS, FCPS (ENT)', 10, 2000, 'tariq.mahar@hms.com', '0300-5500011', 'E-120');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Nida Pirzada', (SELECT department_id FROM departments WHERE name = 'ENT'), 'MBBS, DLO', 6, 1600, 'nida.pirzada@hms.com', '0300-5500012', 'E-121');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Zubair Khoso', (SELECT department_id FROM departments WHERE name = 'Pulmonology'), 'MBBS, FCPS (Pulmonology)', 13, 2600, 'zubair.khoso@hms.com', '0300-5500013', 'P-140');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Saima Bhutto', (SELECT department_id FROM departments WHERE name = 'Pulmonology'), 'MBBS, MRCP', 8, 2300, 'saima.bhutto@hms.com', '0300-5500014', 'P-141');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Asad Ansari', (SELECT department_id FROM departments WHERE name = 'General Medicine'), 'MBBS, FCPS (Medicine)', 15, 1500, 'asad.ansari@hms.com', '0300-5500015', 'M-001');
INSERT INTO doctors (full_name, department_id, qualification, experience_years, consultation_fee, email, phone, room_no)
  VALUES ('Dr. Farah Junejo', (SELECT department_id FROM departments WHERE name = 'General Medicine'), 'MBBS', 3, 1000, 'farah.junejo@hms.com', '0300-5500016', 'M-002');

-- Weekly schedules
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Ayesha Siddiqui'), 'MON', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Ayesha Siddiqui'), 'WED', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Ayesha Siddiqui'), 'FRI', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Imran Qureshi'), 'TUE', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Imran Qureshi'), 'THU', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Imran Qureshi'), 'SAT', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Sana Memon'), 'MON', '10:00', '14:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Sana Memon'), 'TUE', '10:00', '14:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Sana Memon'), 'THU', '10:00', '14:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Faisal Shaikh'), 'WED', '15:00', '19:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Faisal Shaikh'), 'FRI', '15:00', '19:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Faisal Shaikh'), 'SAT', '15:00', '19:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Hira Baloch'), 'MON', '11:00', '15:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Hira Baloch'), 'WED', '11:00', '15:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Hira Baloch'), 'SAT', '11:00', '15:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Usman Abbasi'), 'TUE', '16:00', '20:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Usman Abbasi'), 'THU', '16:00', '20:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Usman Abbasi'), 'FRI', '16:00', '20:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Kamran Soomro'), 'MON', '09:00', '12:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Kamran Soomro'), 'THU', '09:00', '12:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Kamran Soomro'), 'SAT', '09:00', '12:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Rabia Jatoi'), 'TUE', '13:00', '17:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Rabia Jatoi'), 'WED', '13:00', '17:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Rabia Jatoi'), 'FRI', '13:00', '17:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Bilal Chandio'), 'MON', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Bilal Chandio'), 'WED', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Bilal Chandio'), 'FRI', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Mehwish Lakho'), 'TUE', '10:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Mehwish Lakho'), 'THU', '10:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Mehwish Lakho'), 'SAT', '10:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Tariq Mahar'), 'MON', '09:00', '12:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Tariq Mahar'), 'TUE', '09:00', '12:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Tariq Mahar'), 'WED', '09:00', '12:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Nida Pirzada'), 'THU', '15:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Nida Pirzada'), 'FRI', '15:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Nida Pirzada'), 'SAT', '15:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Zubair Khoso'), 'MON', '16:00', '20:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Zubair Khoso'), 'WED', '16:00', '20:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Zubair Khoso'), 'THU', '16:00', '20:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Saima Bhutto'), 'TUE', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Saima Bhutto'), 'FRI', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Saima Bhutto'), 'SAT', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Asad Ansari'), 'MON', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Asad Ansari'), 'TUE', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Asad Ansari'), 'WED', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Asad Ansari'), 'THU', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Asad Ansari'), 'FRI', '09:00', '13:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Farah Junejo'), 'MON', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Farah Junejo'), 'TUE', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Farah Junejo'), 'WED', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Farah Junejo'), 'THU', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Farah Junejo'), 'FRI', '14:00', '18:00');
INSERT INTO doctor_schedules (doctor_id, day_of_week, start_time, end_time) VALUES ((SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Farah Junejo'), 'SAT', '14:00', '18:00');

-- Accounts
INSERT INTO users (full_name, email, password_hash, phone, role)
  VALUES ('System Administrator', 'admin@hms.com',
          'pbkdf2:sha256:600000$sthPVVRExsvYWURI$5d5d808725cdc36a83c443636c7f48bda566e6586be6f913b6efdf4ccc57571d',
          '0300-1111111', 'ADMIN');

INSERT INTO users (full_name, email, password_hash, phone, role)
  VALUES ('Ahmed Khan', 'patient@hms.com',
          'pbkdf2:sha256:600000$JzvXpueDwEXsoqpG$9826d46ab4454570b405fcd88fab00d8de108c36df991f9ac0376a4daea63994',
          '0312-3456789', 'PATIENT');

INSERT INTO patients (user_id, gender, date_of_birth, blood_group, address, emergency_contact)
  VALUES ((SELECT user_id FROM users WHERE email = 'patient@hms.com'), 'MALE',
          DATE '2002-04-15', 'B+', 'House 12, Block B, Gulshan-e-Iqbal, Karachi', '0333-9876543');

-- A few past appointments so history, feedback and reports have data.
-- (Inserted before the triggers in 05_triggers.sql exist, because the
--  date-check trigger does not allow dates in the past.)
INSERT INTO appointments (ref_no, patient_id, doctor_id, appt_date, time_slot, reason, status, admin_remarks)
  VALUES ('APT-' || LPAD(seq_appt_ref.NEXTVAL, 6, '0'),
          (SELECT patient_id FROM patients WHERE emergency_contact = '0333-9876543'),
          (SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Asad Ansari'),
          TRUNC(SYSDATE) - 21, '09:30', 'Fever and body ache for three days', 'COMPLETED', 'Checked, medicines prescribed');

INSERT INTO appointments (ref_no, patient_id, doctor_id, appt_date, time_slot, reason, status, admin_remarks)
  VALUES ('APT-' || LPAD(seq_appt_ref.NEXTVAL, 6, '0'),
          (SELECT patient_id FROM patients WHERE emergency_contact = '0333-9876543'),
          (SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Hira Baloch'),
          TRUNC(SYSDATE) - 10, '11:30', 'Skin rash on arms', 'COMPLETED', 'Follow-up in one month');

INSERT INTO appointments (ref_no, patient_id, doctor_id, appt_date, time_slot, reason, status)
  VALUES ('APT-' || LPAD(seq_appt_ref.NEXTVAL, 6, '0'),
          (SELECT patient_id FROM patients WHERE emergency_contact = '0333-9876543'),
          (SELECT doctor_id FROM doctors WHERE full_name = 'Dr. Tariq Mahar'),
          TRUNC(SYSDATE) - 4, '10:00', 'Ear pain', 'CANCELLED');

INSERT INTO feedback (appointment_id, rating, comments)
  VALUES ((SELECT appointment_id FROM appointments WHERE ref_no = 'APT-000001'), 5,
          'Very cooperative doctor, explained everything clearly.');

COMMIT;
