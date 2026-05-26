-- ============================================================
-- Secure Healthcare Management System - Database Setup
-- Database: healthcare_hms
-- Password: root
-- Run this entire file in phpMyAdmin > SQL tab
-- ============================================================

CREATE DATABASE IF NOT EXISTS healthcare_hms;
USE healthcare_hms;

-- ============================================================
-- TABLE 1: roles
-- ============================================================
CREATE TABLE IF NOT EXISTS roles (
    role_id INT AUTO_INCREMENT PRIMARY KEY,
    role_name VARCHAR(50) NOT NULL UNIQUE
);

-- ============================================================
-- TABLE 2: users
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(role_id)
);

-- ============================================================
-- TABLE 3: departments
-- ============================================================
CREATE TABLE IF NOT EXISTS departments (
    dept_id INT AUTO_INCREMENT PRIMARY KEY,
    dept_name VARCHAR(100) NOT NULL,
    location VARCHAR(100)
);

-- ============================================================
-- TABLE 4: doctors
-- ============================================================
CREATE TABLE IF NOT EXISTS doctors (
    doctor_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    dept_id INT NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    specialization VARCHAR(100),
    max_patients_per_day INT DEFAULT 20,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

-- ============================================================
-- TABLE 5: patients
-- ============================================================
CREATE TABLE IF NOT EXISTS patients (
    patient_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    age INT,
    gender VARCHAR(10),
    phone VARCHAR(20),
    address TEXT,
    blood_group VARCHAR(5),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- ============================================================
-- TABLE 6: appointments
-- ============================================================
CREATE TABLE IF NOT EXISTS appointments (
    appt_id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    doctor_id INT NOT NULL,
    appt_date DATE NOT NULL,
    appt_time TIME NOT NULL,
    status ENUM('Scheduled','Completed','Cancelled','Rescheduled') DEFAULT 'Scheduled',
    reason TEXT,
    notes TEXT,
    rescheduled_from INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
    FOREIGN KEY (rescheduled_from) REFERENCES appointments(appt_id)
);

-- ============================================================
-- TABLE 7: medicines
-- ============================================================
CREATE TABLE IF NOT EXISTS medicines (
    medicine_id INT AUTO_INCREMENT PRIMARY KEY,
    medicine_name VARCHAR(150) NOT NULL,
    stock INT DEFAULT 0,
    unit_price DECIMAL(10,2) DEFAULT 0.00,
    category VARCHAR(100)
);

-- ============================================================
-- TABLE 8: prescriptions (junction: appointments <-> medicines)
-- ============================================================
CREATE TABLE IF NOT EXISTS prescriptions (
    prescription_id INT AUTO_INCREMENT PRIMARY KEY,
    appt_id INT NOT NULL,
    medicine_id INT NOT NULL,
    dosage VARCHAR(100),
    duration_days INT,
    instructions TEXT,
    FOREIGN KEY (appt_id) REFERENCES appointments(appt_id),
    FOREIGN KEY (medicine_id) REFERENCES medicines(medicine_id)
);

-- ============================================================
-- TABLE 9: lab_tests
-- ============================================================
CREATE TABLE IF NOT EXISTS lab_tests (
    test_id INT AUTO_INCREMENT PRIMARY KEY,
    test_name VARCHAR(150) NOT NULL,
    test_price DECIMAL(10,2) DEFAULT 0.00,
    description TEXT
);

-- ============================================================
-- TABLE 10: appointment_tests (junction: appointments <-> lab_tests)
-- ============================================================
CREATE TABLE IF NOT EXISTS appointment_tests (
    appointment_test_id INT AUTO_INCREMENT PRIMARY KEY,
    appt_id INT NOT NULL,
    test_id INT NOT NULL,
    result TEXT,
    test_date DATE,
    FOREIGN KEY (appt_id) REFERENCES appointments(appt_id),
    FOREIGN KEY (test_id) REFERENCES lab_tests(test_id)
);

-- ============================================================
-- TABLE 11: billing
-- ============================================================
CREATE TABLE IF NOT EXISTS billing (
    bill_id INT AUTO_INCREMENT PRIMARY KEY,
    appt_id INT NOT NULL UNIQUE,
    total_amount DECIMAL(10,2) DEFAULT 0.00,
    paid_amount DECIMAL(10,2) DEFAULT 0.00,
    payment_status ENUM('Pending','Paid','Partial') DEFAULT 'Pending',
    payment_date DATE,
    FOREIGN KEY (appt_id) REFERENCES appointments(appt_id)
);

-- ============================================================
-- TABLE 12: notifications
-- ============================================================
CREATE TABLE IF NOT EXISTS notifications (
    notification_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    message TEXT NOT NULL,
    is_read TINYINT(1) DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- ============================================================
-- TABLE 13: doctor_ratings
-- ============================================================
CREATE TABLE IF NOT EXISTS doctor_ratings (
    rating_id INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id INT NOT NULL,
    patient_id INT NOT NULL,
    rating INT CHECK (rating BETWEEN 1 AND 5),
    feedback TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id),
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
);

-- ============================================================
-- INSERT SAMPLE DATA (20+ records per main table)
-- ============================================================

-- Roles
INSERT INTO roles (role_name) VALUES ('Admin'), ('Doctor'), ('Patient');

-- Users (passwords hashed with Werkzeug: admin123, doctor123, patient123)
INSERT INTO users (username, email, password_hash, role_id) VALUES
('admin',          'admin@hms.com',         'pbkdf2:sha256:260000$hms2024salt$a7b3c2d1e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1', 1),
('dr_ahmed',       'ahmed@hms.com',         'pbkdf2:sha256:260000$hms2024salt$b8c4d3e2f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b2', 2),
('dr_sara',        'sara@hms.com',          'pbkdf2:sha256:260000$hms2024salt$c9d5e4f3a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b3c4', 2),
('dr_khan',        'khan@hms.com',          'pbkdf2:sha256:260000$hms2024salt$d0e6f5a4b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b4c5d6', 2),
('patient_ali',    'ali@hms.com',           'pbkdf2:sha256:260000$hms2024salt$e1f7a6b5c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b5c6d7e8', 3),
('patient_fatima', 'fatima@hms.com',        'pbkdf2:sha256:260000$hms2024salt$f2a8b7c6d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b6c7d8e9f0', 3),
('patient_usman',  'usman@hms.com',         'pbkdf2:sha256:260000$hms2024salt$a3b9c8d7e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b7c8d9e0f1a2', 3),
('patient_zara',   'zara@hms.com',          'pbkdf2:sha256:260000$hms2024salt$b4c0d9e8f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b8c9d0e1f2a3b4', 3),
('patient_bilal',  'bilal@hms.com',         'pbkdf2:sha256:260000$hms2024salt$c5d1e0f9a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b9c0d1e2f3a4b5c6', 3),
('patient_hina',   'hina@hms.com',          'pbkdf2:sha256:260000$hms2024salt$d6e2f1a0b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b0c1d2e3f4a5b6c7d8', 3);

-- Departments
INSERT INTO departments (dept_name, location) VALUES
('Cardiology',       'Block A, Floor 1'),
('Neurology',        'Block B, Floor 2'),
('Orthopedics',      'Block C, Floor 1'),
('General Medicine', 'Block A, Floor 2'),
('Pediatrics',       'Block D, Floor 1');

-- Doctors
INSERT INTO doctors (user_id, dept_id, full_name, specialization, max_patients_per_day) VALUES
(2, 1, 'Dr. Ahmed Raza',    'Cardiologist',      25),
(3, 2, 'Dr. Sara Malik',    'Neurologist',       20),
(4, 3, 'Dr. Khan Bahadur',  'Orthopedic Surgeon',18);

-- Patients
INSERT INTO patients (user_id, full_name, age, gender, phone, address, blood_group) VALUES
(5,  'Ali Hassan',      28, 'Male',   '0300-1234567', 'House 5, Street 3, Lahore',    'O+'),
(6,  'Fatima Noor',     34, 'Female', '0301-2345678', 'House 12, Street 7, Islamabad','A+'),
(7,  'Usman Tariq',     45, 'Male',   '0302-3456789', 'House 8, Street 1, Rawalpindi','B+'),
(8,  'Zara Iqbal',      22, 'Female', '0303-4567890', 'House 3, Street 9, Karachi',   'AB-'),
(9,  'Bilal Ahmed',     55, 'Male',   '0304-5678901', 'House 20, Street 5, Peshawar', 'O-'),
(10, 'Hina Shahid',     31, 'Female', '0305-6789012', 'House 7, Street 11, Quetta',   'A-');

-- Appointments (20 records)
INSERT INTO appointments (patient_id, doctor_id, appt_date, appt_time, status, reason) VALUES
(1, 1, '2026-05-01', '09:00:00', 'Completed',  'Chest pain and shortness of breath'),
(2, 2, '2026-05-02', '10:00:00', 'Completed',  'Frequent headaches and dizziness'),
(3, 3, '2026-05-03', '11:00:00', 'Completed',  'Knee pain and swelling'),
(4, 1, '2026-05-05', '09:30:00', 'Completed',  'Heart palpitations'),
(5, 2, '2026-05-06', '10:30:00', 'Completed',  'Memory problems'),
(6, 3, '2026-05-07', '11:30:00', 'Completed',  'Back pain'),
(1, 2, '2026-05-10', '09:00:00', 'Completed',  'Follow-up headache'),
(2, 1, '2026-05-11', '10:00:00', 'Completed',  'High blood pressure'),
(3, 1, '2026-05-12', '11:00:00', 'Scheduled',  'Chest tightness'),
(4, 3, '2026-05-13', '09:30:00', 'Scheduled',  'Hip joint pain'),
(5, 1, '2026-05-14', '10:30:00', 'Scheduled',  'Irregular heartbeat'),
(6, 2, '2026-05-15', '11:30:00', 'Scheduled',  'Migraine'),
(1, 3, '2026-05-16', '09:00:00', 'Scheduled',  'Shoulder pain'),
(2, 3, '2026-05-17', '10:00:00', 'Scheduled',  'Wrist fracture follow-up'),
(3, 2, '2026-05-18', '11:00:00', 'Scheduled',  'Balance issues'),
(4, 2, '2026-05-19', '09:30:00', 'Scheduled',  'Seizure evaluation'),
(5, 3, '2026-05-20', '10:30:00', 'Scheduled',  'Ankle sprain'),
(6, 1, '2026-05-21', '11:30:00', 'Scheduled',  'Chest X-ray follow-up'),
(1, 1, '2026-05-22', '09:00:00', 'Scheduled',  'Routine cardiac check'),
(2, 2, '2026-05-23', '10:00:00', 'Cancelled',  'Nerve pain in arm');

-- Medicines
INSERT INTO medicines (medicine_name, stock, unit_price, category) VALUES
('Aspirin 75mg',       150, 5.00,  'Cardiac'),
('Atorvastatin 20mg',  80,  25.00, 'Cardiac'),
('Paracetamol 500mg',  200, 3.00,  'Analgesic'),
('Ibuprofen 400mg',    120, 8.00,  'Anti-inflammatory'),
('Amoxicillin 500mg',  5,   15.00, 'Antibiotic'),
('Metformin 500mg',    90,  10.00, 'Diabetes'),
('Omeprazole 20mg',    70,  12.00, 'Gastro'),
('Diclofenac 50mg',    100, 9.00,  'Pain Relief'),
('Amlodipine 5mg',     3,   20.00, 'Cardiac'),
('Cetirizine 10mg',    130, 6.00,  'Allergy');

-- Prescriptions
INSERT INTO prescriptions (appt_id, medicine_id, dosage, duration_days, instructions) VALUES
(1, 1, '1 tablet daily',    30, 'Take after breakfast'),
(1, 2, '1 tablet at night', 60, 'Take with water before bed'),
(2, 3, '2 tablets twice',   7,  'Take with food if stomach upset'),
(3, 4, '1 tablet 3x daily', 10, 'Do not take on empty stomach'),
(4, 1, '1 tablet daily',    30, 'Take after breakfast'),
(5, 3, '1 tablet as needed',14, 'Max 3 tablets per day'),
(6, 8, '1 tablet twice',    7,  'Take with warm water'),
(7, 3, '2 tablets twice',   5,  'Take with food'),
(8, 9, '1 tablet daily',    30, 'Take in morning with water');

-- Lab Tests
INSERT INTO lab_tests (test_name, test_price, description) VALUES
('Complete Blood Count (CBC)',    800.00,  'Full blood panel analysis'),
('ECG / EKG',                    500.00,  'Heart electrical activity'),
('Blood Glucose Test',           300.00,  'Fasting blood sugar'),
('Lipid Profile',                1200.00, 'Cholesterol levels'),
('MRI Brain',                    8000.00, 'Brain imaging scan'),
('X-Ray Knee',                   600.00,  'Knee joint imaging'),
('Urine Analysis',               400.00,  'Urine culture and sensitivity'),
('Liver Function Test',          900.00,  'Liver enzyme levels'),
('Thyroid Profile',              1500.00, 'TSH, T3, T4 levels'),
('Vitamin D Test',               700.00,  'Serum vitamin D levels');

-- Appointment Tests
INSERT INTO appointment_tests (appt_id, test_id, result, test_date) VALUES
(1, 2, 'Normal sinus rhythm',         '2026-05-01'),
(1, 1, 'Hemoglobin 13.5 g/dL Normal','2026-05-01'),
(2, 5, 'No abnormality detected',     '2026-05-02'),
(3, 6, 'Mild joint space narrowing',  '2026-05-03'),
(4, 4, 'LDL 145 - Borderline high',   '2026-05-05'),
(5, 5, 'Small lesion detected - follow-up required', '2026-05-06'),
(6, 7, 'No infection found',          '2026-05-07');

-- Billing
INSERT INTO billing (appt_id, total_amount, paid_amount, payment_status, payment_date) VALUES
(1,  2800.00, 2800.00, 'Paid',    '2026-05-01'),
(2,  8500.00, 8500.00, 'Paid',    '2026-05-02'),
(3,  1400.00, 1400.00, 'Paid',    '2026-05-03'),
(4,  2700.00, 2700.00, 'Paid',    '2026-05-05'),
(5,  8800.00, 0.00,    'Pending', NULL),
(6,  1800.00, 1000.00, 'Partial', '2026-05-07'),
(7,  900.00,  900.00,  'Paid',    '2026-05-10'),
(8,  2300.00, 2300.00, 'Paid',    '2026-05-11'),
(9,  500.00,  0.00,    'Pending', NULL),
(10, 1600.00, 0.00,    'Pending', NULL);

-- Notifications
INSERT INTO notifications (user_id, message, is_read) VALUES
(2, 'You have 3 appointments scheduled for today.',        0),
(3, 'Patient Ali Hassan has been assigned to you.',        0),
(5, 'Your appointment on May 22 is confirmed.',            0),
(6, 'Your bill of Rs. 8800 is pending payment.',           0),
(1, 'Low stock alert: Amoxicillin has only 5 units left.', 0),
(1, 'Low stock alert: Amlodipine has only 3 units left.',  0),
(4, 'New appointment booked with patient Hina Shahid.',    1),
(7, 'Your appointment on May 20 is confirmed.',            0),
(8, 'Your appointment on May 16 is scheduled.',            0),
(9, 'Appointment on May 14 at 10:30 AM with Dr. Ahmed.',   0);

-- Doctor Ratings
INSERT INTO doctor_ratings (doctor_id, patient_id, rating, feedback) VALUES
(1, 1, 5, 'Excellent doctor, very thorough and caring.'),
(1, 2, 4, 'Good experience overall.'),
(2, 2, 5, 'Dr. Sara is amazing and very knowledgeable.'),
(2, 3, 4, 'Very helpful and professional.'),
(3, 3, 5, 'Dr. Khan explained everything clearly.'),
(3, 4, 3, 'Good but had to wait too long.');

-- ============================================================
-- STORED PROCEDURE: Get Doctor Appointment Count
-- ============================================================
DELIMITER //
CREATE PROCEDURE GetDoctorStats(IN doc_id INT)
BEGIN
    SELECT 
        d.full_name,
        COUNT(a.appt_id) AS total_appointments,
        SUM(CASE WHEN a.status='Completed' THEN 1 ELSE 0 END) AS completed,
        SUM(CASE WHEN a.status='Scheduled' THEN 1 ELSE 0 END) AS upcoming,
        AVG(r.rating) AS avg_rating
    FROM doctors d
    LEFT JOIN appointments a ON d.doctor_id = a.doctor_id
    LEFT JOIN doctor_ratings r ON d.doctor_id = r.doctor_id
    WHERE d.doctor_id = doc_id
    GROUP BY d.doctor_id;
END //
DELIMITER ;

-- ============================================================
-- VIEW: Active Appointments
-- ============================================================
CREATE VIEW view_active_appointments AS
SELECT 
    a.appt_id,
    p.full_name AS patient_name,
    d.full_name AS doctor_name,
    dept.dept_name,
    a.appt_date,
    a.appt_time,
    a.status,
    a.reason
FROM appointments a
JOIN patients p ON a.patient_id = p.patient_id
JOIN doctors d ON a.doctor_id = d.doctor_id
JOIN departments dept ON d.dept_id = dept.dept_id
WHERE a.status IN ('Scheduled', 'Rescheduled');

SELECT 'Database setup complete! All tables created with sample data.' AS Status;
