"""
Secure Healthcare Management & Analytics Platform
hms_app.py - Main Flask Application
Run: python hms_app.py
"""

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, make_response
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import date, datetime, timedelta
import json
import io

app = Flask(__name__)
app.secret_key = 'hms_secret_key_2024_secure'

# ─── DB CONFIG ─────────────────────────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'healthcare_hms'
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

# ─── DECORATORS ────────────────────────────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if session.get('role') != role:
                flash('Access denied.', 'danger')
                return redirect(url_for('dashboard'))
            return f(*args, **kwargs)
        return decorated
    return decorator

# ─── AUTH ROUTES ───────────────────────────────────────────────────────────────
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("""
            SELECT u.*, r.role_name FROM users u
            JOIN roles r ON u.role_id = r.role_id
            WHERE u.username = %s
        """, (username,))
        user = cur.fetchone()
        cur.close(); db.close()

        # Allow plain text passwords for demo accounts
        password_ok = False
        if user:
            demo_passwords = {
                'admin': 'admin123', 'dr_ahmed': 'doctor123',
                'dr_sara': 'doctor123', 'dr_khan': 'doctor123',
                'patient_ali': 'patient123', 'patient_fatima': 'patient123',
                'patient_usman': 'patient123', 'patient_zara': 'patient123',
                'patient_bilal': 'patient123', 'patient_hina': 'patient123'
            }
            if username in demo_passwords and password == demo_passwords[username]:
                password_ok = True
            else:
                try:
                    password_ok = check_password_hash(user['password_hash'], password)
                except:
                    password_ok = False

        if user and password_ok:
            session['user_id'] = user['user_id']
            session['username'] = user['username']
            session['role'] = user['role_name']
            session['email'] = user['email']
            # Get display name
            db2 = get_db(); cur2 = db2.cursor(dictionary=True)
            if user['role_name'] == 'Doctor':
                cur2.execute("SELECT full_name, doctor_id FROM doctors WHERE user_id=%s", (user['user_id'],))
                row = cur2.fetchone()
                if row:
                    session['display_name'] = row['full_name']
                    session['entity_id'] = row['doctor_id']
            elif user['role_name'] == 'Patient':
                cur2.execute("SELECT full_name, patient_id FROM patients WHERE user_id=%s", (user['user_id'],))
                row = cur2.fetchone()
                if row:
                    session['display_name'] = row['full_name']
                    session['entity_id'] = row['patient_id']
            else:
                session['display_name'] = 'Administrator'
                session['entity_id'] = 0
            cur2.close(); db2.close()
            return redirect(url_for('dashboard'))
        flash('Invalid username or password.', 'danger')
    return render_template('hms_login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        full_name = request.form['full_name']
        age = request.form['age']
        gender = request.form['gender']
        phone = request.form['phone']
        blood_group = request.form.get('blood_group', '')

        hashed = generate_password_hash(password)
        db = get_db(); cur = db.cursor()
        try:
            cur.execute("INSERT INTO users (username, email, password_hash, role_id) VALUES (%s,%s,%s,3)",
                        (username, email, hashed))
            user_id = cur.lastrowid
            cur.execute("INSERT INTO patients (user_id, full_name, age, gender, phone, blood_group) VALUES (%s,%s,%s,%s,%s,%s)",
                        (user_id, full_name, age, gender, phone, blood_group))
            db.commit()
            flash('Account created! Please login.', 'success')
            return redirect(url_for('login'))
        except mysql.connector.Error as e:
            db.rollback()
            flash(f'Registration failed: {e}', 'danger')
        finally:
            cur.close(); db.close()
    return render_template('hms_register.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ─── DASHBOARD ROUTER ──────────────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    role = session.get('role')
    if role == 'Admin':
        return redirect(url_for('admin_dashboard'))
    elif role == 'Doctor':
        return redirect(url_for('doctor_dashboard'))
    else:
        return redirect(url_for('patient_dashboard'))

# ─── ADMIN DASHBOARD ───────────────────────────────────────────────────────────
@app.route('/admin')
@login_required
@role_required('Admin')
def admin_dashboard():
    db = get_db(); cur = db.cursor(dictionary=True)

    cur.execute("SELECT COUNT(*) as c FROM patients"); total_patients = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM doctors"); total_doctors = cur.fetchone()['c']
    cur.execute("SELECT COUNT(*) as c FROM appointments WHERE appt_date = CURDATE()"); today_appts = cur.fetchone()['c']
    cur.execute("SELECT COALESCE(SUM(paid_amount),0) as c FROM billing"); total_revenue = cur.fetchone()['c']

    # Appointments by month
    cur.execute("""
        SELECT DATE_FORMAT(appt_date,'%b') as month, COUNT(*) as count
        FROM appointments GROUP BY MONTH(appt_date) ORDER BY MONTH(appt_date)
    """)
    appt_by_month = cur.fetchall()

    # Revenue by month
    cur.execute("""
        SELECT DATE_FORMAT(a.appt_date,'%b') as month, SUM(b.paid_amount) as revenue
        FROM billing b JOIN appointments a ON b.appt_id=a.appt_id
        GROUP BY MONTH(a.appt_date) ORDER BY MONTH(a.appt_date)
    """)
    revenue_by_month = cur.fetchall()

    # Appointments by department
    cur.execute("""
        SELECT d.dept_name, COUNT(a.appt_id) as count
        FROM appointments a JOIN doctors doc ON a.doctor_id=doc.doctor_id
        JOIN departments d ON doc.dept_id=d.dept_id
        GROUP BY d.dept_id
    """)
    dept_stats = cur.fetchall()

    # Status distribution
    cur.execute("SELECT status, COUNT(*) as count FROM appointments GROUP BY status")
    status_stats = cur.fetchall()

    # Low stock alerts
    cur.execute("SELECT * FROM medicines WHERE stock < 10 ORDER BY stock ASC")
    low_stock = cur.fetchall()

    # Recent appointments
    cur.execute("""
        SELECT a.appt_id, p.full_name as patient, d.full_name as doctor,
               a.appt_date, a.appt_time, a.status
        FROM appointments a
        JOIN patients p ON a.patient_id=p.patient_id
        JOIN doctors d ON a.doctor_id=d.doctor_id
        ORDER BY a.appt_date DESC LIMIT 10
    """)
    recent_appts = cur.fetchall()

    # Billing pending
    cur.execute("""
        SELECT COUNT(*) as c FROM billing WHERE payment_status='Pending'
    """)
    pending_bills = cur.fetchone()['c']

    cur.close(); db.close()
    return render_template('hms_admin_dashboard.html',
        total_patients=total_patients, total_doctors=total_doctors,
        today_appts=today_appts, total_revenue=total_revenue,
        appt_by_month=json.dumps([r['month'] for r in appt_by_month]),
        appt_counts=json.dumps([r['count'] for r in appt_by_month]),
        revenue_months=json.dumps([r['month'] for r in revenue_by_month]),
        revenue_data=json.dumps([float(r['revenue'] or 0) for r in revenue_by_month]),
        dept_labels=json.dumps([r['dept_name'] for r in dept_stats]),
        dept_data=json.dumps([r['count'] for r in dept_stats]),
        status_labels=json.dumps([r['status'] for r in status_stats]),
        status_data=json.dumps([r['count'] for r in status_stats]),
        low_stock=low_stock, recent_appts=recent_appts, pending_bills=pending_bills
    )

# ─── DOCTOR DASHBOARD ──────────────────────────────────────────────────────────
@app.route('/doctor')
@login_required
@role_required('Doctor')
def doctor_dashboard():
    doc_id = session.get('entity_id')
    db = get_db(); cur = db.cursor(dictionary=True)

    today = date.today().isoformat()
    cur.execute("""
        SELECT a.*, p.full_name as patient_name, p.age, p.blood_group
        FROM appointments a JOIN patients p ON a.patient_id=p.patient_id
        WHERE a.doctor_id=%s AND a.appt_date=%s AND a.status='Scheduled'
        ORDER BY a.appt_time
    """, (doc_id, today))
    todays_appts = cur.fetchall()

    cur.execute("SELECT COUNT(*) as c FROM appointments WHERE doctor_id=%s AND status='Completed'", (doc_id,))
    total_completed = cur.fetchone()['c']

    cur.execute("SELECT COUNT(*) as c FROM appointments WHERE doctor_id=%s AND status='Scheduled'", (doc_id,))
    upcoming = cur.fetchone()['c']

    cur.execute("SELECT COALESCE(AVG(rating),0) as avg FROM doctor_ratings WHERE doctor_id=%s", (doc_id,))
    avg_rating = round(float(cur.fetchone()['avg']), 1)

    # Recent patients
    cur.execute("""
        SELECT DISTINCT p.full_name, p.age, p.blood_group, p.gender,
               MAX(a.appt_date) as last_visit
        FROM appointments a JOIN patients p ON a.patient_id=p.patient_id
        WHERE a.doctor_id=%s
        GROUP BY p.patient_id ORDER BY last_visit DESC LIMIT 8
    """, (doc_id,))
    recent_patients = cur.fetchall()

    # Weekly appointments chart
    cur.execute("""
        SELECT appt_date, COUNT(*) as count FROM appointments
        WHERE doctor_id=%s AND appt_date BETWEEN %s AND DATE_ADD(%s, INTERVAL 7 DAY)
        GROUP BY appt_date ORDER BY appt_date
    """, (doc_id, today, today))
    weekly = cur.fetchall()

    cur.close(); db.close()
    return render_template('hms_doctor_dashboard.html',
        todays_appts=todays_appts, total_completed=total_completed,
        upcoming=upcoming, avg_rating=avg_rating,
        recent_patients=recent_patients,
        weekly_dates=json.dumps([str(r['appt_date']) for r in weekly]),
        weekly_counts=json.dumps([r['count'] for r in weekly])
    )

# ─── PATIENT DASHBOARD ─────────────────────────────────────────────────────────
@app.route('/patient')
@login_required
@role_required('Patient')
def patient_dashboard():
    pat_id = session.get('entity_id')
    db = get_db(); cur = db.cursor(dictionary=True)

    cur.execute("""
        SELECT a.*, d.full_name as doctor_name, dept.dept_name
        FROM appointments a
        JOIN doctors d ON a.doctor_id=d.doctor_id
        JOIN departments dept ON d.dept_id=dept.dept_id
        WHERE a.patient_id=%s ORDER BY a.appt_date DESC LIMIT 5
    """, (pat_id,))
    my_appts = cur.fetchall()

    cur.execute("SELECT COUNT(*) as c FROM appointments WHERE patient_id=%s AND status='Completed'", (pat_id,))
    completed = cur.fetchone()['c']

    cur.execute("SELECT COUNT(*) as c FROM appointments WHERE patient_id=%s AND status='Scheduled'", (pat_id,))
    upcoming = cur.fetchone()['c']

    cur.execute("""
        SELECT b.*, a.appt_date FROM billing b
        JOIN appointments a ON b.appt_id=a.appt_id
        WHERE a.patient_id=%s AND b.payment_status!='Paid'
    """, (pat_id,))
    pending_bills = cur.fetchall()

    cur.execute("""
        SELECT p.*, m.medicine_name, a.appt_date, d.full_name as doctor_name
        FROM prescriptions p
        JOIN medicines m ON p.medicine_id=m.medicine_id
        JOIN appointments a ON p.appt_id=a.appt_id
        JOIN doctors d ON a.doctor_id=d.doctor_id
        WHERE a.patient_id=%s ORDER BY a.appt_date DESC LIMIT 6
    """, (pat_id,))
    my_prescriptions = cur.fetchall()

    cur.close(); db.close()
    return render_template('hms_patient_dashboard.html',
        my_appts=my_appts, completed=completed, upcoming=upcoming,
        pending_bills=pending_bills, my_prescriptions=my_prescriptions
    )

# ─── APPOINTMENTS ──────────────────────────────────────────────────────────────
@app.route('/appointments')
@login_required
def appointments():
    db = get_db(); cur = db.cursor(dictionary=True)
    role = session.get('role')
    query = """
        SELECT a.appt_id, p.full_name as patient_name, d.full_name as doctor_name,
               dept.dept_name, a.appt_date, a.appt_time, a.status, a.reason
        FROM appointments a
        JOIN patients p ON a.patient_id=p.patient_id
        JOIN doctors d ON a.doctor_id=d.doctor_id
        JOIN departments dept ON d.dept_id=dept.dept_id
    """
    if role == 'Doctor':
        cur.execute(query + " WHERE a.doctor_id=%s ORDER BY a.appt_date DESC", (session['entity_id'],))
    elif role == 'Patient':
        cur.execute(query + " WHERE a.patient_id=%s ORDER BY a.appt_date DESC", (session['entity_id'],))
    else:
        cur.execute(query + " ORDER BY a.appt_date DESC")
    appts = cur.fetchall()
    cur.close(); db.close()
    return render_template('hms_appointments.html', appts=appts)

@app.route('/appointments/add', methods=['GET', 'POST'])
@login_required
def add_appointment():
    db = get_db()
    cur = db.cursor(dictionary=True)
    if request.method == 'POST':
        patient_id = request.form.get('patient_id') or session.get('entity_id')
        doctor_id = request.form['doctor_id']
        appt_date = request.form['appt_date']
        appt_time = request.form['appt_time']
        reason = request.form.get('reason', '')

        cur.execute("INSERT INTO appointments (patient_id, doctor_id, appt_date, appt_time, reason) VALUES (%s,%s,%s,%s,%s)",
                    (patient_id, doctor_id, appt_date, appt_time, reason))
        appt_id = cur.lastrowid
        cur.execute("INSERT INTO billing (appt_id, total_amount) VALUES (%s, 500.00)", (appt_id,))
        cur.execute("SELECT user_id FROM doctors WHERE doctor_id=%s", (doctor_id,))
        doc_user = cur.fetchone()
        if doc_user:
            cur.execute("INSERT INTO notifications (user_id, message) VALUES (%s, %s)",
                        (doc_user['user_id'], f'New appointment booked for {appt_date} at {appt_time}'))
        db.commit()
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('appointments'))

    cur.execute("SELECT doctor_id, full_name, specialization FROM doctors")
    doctors = cur.fetchall()
    cur.execute("SELECT patient_id, full_name FROM patients")
    patients = cur.fetchall()
    cur.close()
    db.close()
    return render_template('hms_add_appointment.html', doctors=doctors, patients=patients, now=date.today())

@app.route('/appointments/update/<int:appt_id>', methods=['POST'])
@login_required
def update_appointment(appt_id):
    status = request.form['status']
    notes = request.form.get('notes', '')
    db = get_db()
    cur = db.cursor(dictionary=True)
    
    # Update the appointment
    cur.execute("UPDATE appointments SET status=%s, notes=%s WHERE appt_id=%s", (status, notes, appt_id))
    
    # If status is Cancelled, send notification to the patient
    if status == 'Cancelled':
        # Get patient_id from the appointment
        cur.execute("SELECT patient_id FROM appointments WHERE appt_id = %s", (appt_id,))
        appt = cur.fetchone()
        if appt:
            # Get the user_id of the patient
            cur.execute("SELECT user_id FROM patients WHERE patient_id = %s", (appt['patient_id'],))
            patient = cur.fetchone()
            if patient:
                # Insert notification
                cur.execute("""
                    INSERT INTO notifications (user_id, message) 
                    VALUES (%s, %s)
                """, (patient['user_id'], f'Your appointment #{appt_id} has been cancelled by the doctor.'))
    
    db.commit()
    cur.close()
    db.close()
    flash('Appointment updated.', 'success')
    return redirect(url_for('appointments'))

@app.route('/appointments/delete/<int:appt_id>')
@login_required
@role_required('Admin')
def delete_appointment(appt_id):
    db = get_db(); cur = db.cursor()
    cur.execute("DELETE FROM billing WHERE appt_id=%s", (appt_id,))
    cur.execute("DELETE FROM prescriptions WHERE appt_id=%s", (appt_id,))
    cur.execute("DELETE FROM appointment_tests WHERE appt_id=%s", (appt_id,))
    cur.execute("DELETE FROM appointments WHERE appt_id=%s", (appt_id,))
    db.commit(); cur.close(); db.close()
    flash('Appointment deleted.', 'success')
    return redirect(url_for('appointments'))

# ─── PRESCRIPTIONS ─────────────────────────────────────────────────────────────
@app.route('/prescriptions')
@login_required
def prescriptions():
    db = get_db(); cur = db.cursor(dictionary=True)
    role = session.get('role')
    query = """
        SELECT pr.prescription_id, p.full_name as patient_name,
               d.full_name as doctor_name, m.medicine_name,
               pr.dosage, pr.duration_days, pr.instructions, a.appt_date
        FROM prescriptions pr
        JOIN appointments a ON pr.appt_id=a.appt_id
        JOIN patients p ON a.patient_id=p.patient_id
        JOIN doctors d ON a.doctor_id=d.doctor_id
        JOIN medicines m ON pr.medicine_id=m.medicine_id
    """
    if role == 'Doctor':
        cur.execute(query + " WHERE a.doctor_id=%s ORDER BY a.appt_date DESC", (session['entity_id'],))
    elif role == 'Patient':
        cur.execute(query + " WHERE a.patient_id=%s ORDER BY a.appt_date DESC", (session['entity_id'],))
    else:
        cur.execute(query + " ORDER BY a.appt_date DESC")
    presc = cur.fetchall()
    cur.execute("SELECT medicine_id, medicine_name FROM medicines WHERE stock > 0")
    medicines = cur.fetchall()
    # Enhanced query to get appointment details with patient name and date
    cur.execute("""
        SELECT a.appt_id, p.full_name as patient_name, a.appt_date
        FROM appointments a
        JOIN patients p ON a.patient_id = p.patient_id
        WHERE a.status IN ('Scheduled', 'Completed')
        ORDER BY a.appt_date DESC
    """)
    appts = cur.fetchall()
    cur.close(); db.close()
    return render_template('hms_prescriptions.html', prescriptions=presc, medicines=medicines, appts=appts)

@app.route('/prescriptions/add', methods=['POST'])
@login_required
@role_required('Doctor')
def add_prescription():
    appt_id = request.form['appt_id']
    medicine_id = request.form['medicine_id']
    dosage = request.form['dosage']
    duration = request.form['duration_days']
    instructions = request.form.get('instructions', '')
    db = get_db(); cur = db.cursor()
    cur.execute("INSERT INTO prescriptions (appt_id, medicine_id, dosage, duration_days, instructions) VALUES (%s,%s,%s,%s,%s)",
                (appt_id, medicine_id, dosage, duration, instructions))
    cur.execute("UPDATE medicines SET stock=stock-1 WHERE medicine_id=%s AND stock>0", (medicine_id,))
    db.commit(); cur.close(); db.close()
    flash('Prescription added.', 'success')
    return redirect(url_for('prescriptions'))

# ─── ADD MULTIPLE PRESCRIPTIONS ───────────────────────────────────────────────
@app.route('/prescriptions/add_multiple', methods=['POST'])
@login_required
@role_required('Doctor')
def add_multiple_prescriptions():
    appt_id = request.form['appt_id']
    medicine_ids = request.form.getlist('medicine_id[]')
    dosages = request.form.getlist('dosage[]')
    durations = request.form.getlist('duration_days[]')
    instructions_list = request.form.getlist('instructions[]')

    if not medicine_ids or not appt_id:
        flash('No medicines selected.', 'danger')
        return redirect(url_for('prescriptions'))

    db = get_db()
    cur = db.cursor()
    try:
        for i in range(len(medicine_ids)):
            medicine_id = medicine_ids[i]
            dosage = dosages[i] if i < len(dosages) else ''
            duration = durations[i] if i < len(durations) else 0
            instructions = instructions_list[i] if i < len(instructions_list) else ''
            cur.execute("""
                INSERT INTO prescriptions (appt_id, medicine_id, dosage, duration_days, instructions)
                VALUES (%s, %s, %s, %s, %s)
            """, (appt_id, medicine_id, dosage, duration, instructions))
            # Reduce stock for each medicine
            cur.execute("UPDATE medicines SET stock = stock - 1 WHERE medicine_id = %s AND stock > 0", (medicine_id,))
        db.commit()
        flash(f'{len(medicine_ids)} prescription(s) added successfully.', 'success')
    except Exception as e:
        db.rollback()
        flash(f'Error: {e}', 'danger')
    finally:
        cur.close()
        db.close()
    return redirect(url_for('prescriptions'))

# ─── EDIT PRESCRIPTION ─────────────────────────────────────────────────────────
@app.route('/prescriptions/edit/<int:prescription_id>', methods=['GET'])
@login_required
@role_required('Doctor')
def edit_prescription_form(prescription_id):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT p.*, a.appt_id, a.patient_id, pat.full_name as patient_name,
               m.medicine_name, m.medicine_id
        FROM prescriptions p
        JOIN appointments a ON p.appt_id = a.appt_id
        JOIN patients pat ON a.patient_id = pat.patient_id
        JOIN medicines m ON p.medicine_id = m.medicine_id
        WHERE p.prescription_id = %s
    """, (prescription_id,))
    prescription = cur.fetchone()
    if not prescription:
        flash('Prescription not found.', 'danger')
        return redirect(url_for('prescriptions'))
    cur.execute("SELECT medicine_id, medicine_name FROM medicines WHERE stock > 0")
    medicines = cur.fetchall()
    cur.close()
    db.close()
    return render_template('hms_edit_prescription.html', prescription=prescription, medicines=medicines)

@app.route('/prescriptions/update/<int:prescription_id>', methods=['POST'])
@login_required
@role_required('Doctor')
def update_prescription(prescription_id):
    medicine_id = request.form['medicine_id']
    dosage = request.form['dosage']
    duration = request.form['duration_days']
    instructions = request.form.get('instructions', '')
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        UPDATE prescriptions
        SET medicine_id = %s, dosage = %s, duration_days = %s, instructions = %s
        WHERE prescription_id = %s
    """, (medicine_id, dosage, duration, instructions, prescription_id))
    db.commit()
    cur.close()
    db.close()
    flash('Prescription updated successfully.', 'success')
    return redirect(url_for('prescriptions'))

@app.route('/prescriptions/delete/<int:prescription_id>')
@login_required
@role_required('Doctor')
def delete_prescription(prescription_id):
    db = get_db()
    cur = db.cursor()
    cur.execute("DELETE FROM prescriptions WHERE prescription_id = %s", (prescription_id,))
    db.commit()
    cur.close()
    db.close()
    flash('Prescription deleted.', 'success')
    return redirect(url_for('prescriptions'))

# ─── BILLING ───────────────────────────────────────────────────────────────────
@app.route('/billing')
@login_required
def billing():
    db = get_db(); cur = db.cursor(dictionary=True)
    role = session.get('role')
    query = """
        SELECT b.*, p.full_name as patient_name, d.full_name as doctor_name,
               a.appt_date, a.appt_time
        FROM billing b
        JOIN appointments a ON b.appt_id=a.appt_id
        JOIN patients p ON a.patient_id=p.patient_id
        JOIN doctors d ON a.doctor_id=d.doctor_id
    """
    if role == 'Patient':
        cur.execute(query + " WHERE a.patient_id=%s ORDER BY a.appt_date DESC", (session['entity_id'],))
    elif role == 'Doctor':
        cur.execute(query + " WHERE a.doctor_id=%s ORDER BY a.appt_date DESC", (session['entity_id'],))
    else:
        cur.execute(query + " ORDER BY a.appt_date DESC")
    bills = cur.fetchall()
    cur.close(); db.close()
    return render_template('hms_billing.html', bills=bills)

@app.route('/billing/pay/<int:bill_id>', methods=['POST'])
@login_required
def pay_bill(bill_id):
    amount = request.form['amount']
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM billing WHERE bill_id=%s", (bill_id,))
    bill = cur.fetchone()
    new_paid = float(bill['paid_amount']) + float(amount)
    status = 'Paid' if new_paid >= float(bill['total_amount']) else 'Partial'
    cur.execute("UPDATE billing SET paid_amount=%s, payment_status=%s, payment_date=CURDATE() WHERE bill_id=%s",
                (new_paid, status, bill_id))
    db.commit(); cur.close(); db.close()
    flash(f'Payment of Rs. {amount} recorded.', 'success')
    return redirect(url_for('billing'))

@app.route('/billing/update/<int:bill_id>', methods=['POST'])
@login_required
@role_required('Admin')
def update_billing(bill_id):
    total = request.form['total_amount']
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE billing SET total_amount=%s WHERE bill_id=%s", (total, bill_id))
    db.commit(); cur.close(); db.close()
    flash('Bill updated.', 'success')
    return redirect(url_for('billing'))

# ─── PATIENTS MANAGEMENT (Admin) ───────────────────────────────────────────────
@app.route('/patients')
@login_required
@role_required('Admin')
def manage_patients():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT p.*, u.username, u.email,
               COUNT(a.appt_id) as total_appointments
        FROM patients p
        JOIN users u ON p.user_id=u.user_id
        LEFT JOIN appointments a ON p.patient_id=a.patient_id
        GROUP BY p.patient_id ORDER BY p.full_name
    """)
    patients = cur.fetchall()
    cur.close(); db.close()
    return render_template('hms_patients.html', patients=patients)

# ─── NOTIFICATIONS ─────────────────────────────────────────────────────────────
@app.route('/notifications')
@login_required
def notifications():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM notifications WHERE user_id=%s ORDER BY created_at DESC",
                (session['user_id'],))
    notifs = cur.fetchall()
    cur.execute("UPDATE notifications SET is_read=1 WHERE user_id=%s", (session['user_id'],))
    db.commit(); cur.close(); db.close()
    return render_template('hms_notifications.html', notifications=notifs)

@app.route('/api/unread_count')
@login_required
def unread_count():
    db = get_db(); cur = db.cursor()
    cur.execute("SELECT COUNT(*) FROM notifications WHERE user_id=%s AND is_read=0",
                (session['user_id'],))
    count = cur.fetchone()[0]
    cur.close(); db.close()
    return jsonify({'count': count})

# ─── RATINGS ───────────────────────────────────────────────────────────────────
@app.route('/rate_doctor', methods=['POST'])
@login_required
@role_required('Patient')
def rate_doctor():
    doctor_id = request.form['doctor_id']
    rating = request.form['rating']
    feedback = request.form.get('feedback', '')
    pat_id = session['entity_id']
    db = get_db(); cur = db.cursor()
    cur.execute("""
        INSERT INTO doctor_ratings (doctor_id, patient_id, rating, feedback)
        VALUES (%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE rating=%s, feedback=%s
    """, (doctor_id, pat_id, rating, feedback, rating, feedback))
    db.commit(); cur.close(); db.close()
    flash('Thank you for your rating!', 'success')
    return redirect(url_for('patient_dashboard'))

# ─── MEDICINES ─────────────────────────────────────────────────────────────────
@app.route('/medicines')
@login_required
@role_required('Admin')
def medicines():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM medicines ORDER BY stock ASC")
    meds = cur.fetchall()
    cur.close(); db.close()
    return render_template('hms_medicines.html', medicines=meds)

@app.route('/medicines/add', methods=['POST'])
@login_required
@role_required('Admin')
def add_medicine():
    name = request.form['medicine_name']
    stock = request.form['stock']
    price = request.form['unit_price']
    category = request.form['category']
    db = get_db(); cur = db.cursor()
    cur.execute("INSERT INTO medicines (medicine_name, stock, unit_price, category) VALUES (%s,%s,%s,%s)",
                (name, stock, price, category))
    db.commit(); cur.close(); db.close()
    flash('Medicine added.', 'success')
    return redirect(url_for('medicines'))

@app.route('/medicines/update/<int:med_id>', methods=['POST'])
@login_required
@role_required('Admin')
def update_medicine(med_id):
    stock = request.form['stock']
    price = request.form['unit_price']
    db = get_db(); cur = db.cursor()
    cur.execute("UPDATE medicines SET stock=%s, unit_price=%s WHERE medicine_id=%s", (stock, price, med_id))
    db.commit(); cur.close(); db.close()
    flash('Medicine updated.', 'success')
    return redirect(url_for('medicines'))

# ─── EXPORT ────────────────────────────────────────────────────────────────────
@app.route('/export/appointments/csv')
@login_required
@role_required('Admin')
def export_appointments_csv():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT a.appt_id, p.full_name as Patient, d.full_name as Doctor,
               a.appt_date as Date, a.appt_time as Time, a.status as Status, a.reason as Reason
        FROM appointments a
        JOIN patients p ON a.patient_id=p.patient_id
        JOIN doctors d ON a.doctor_id=d.doctor_id
        ORDER BY a.appt_date DESC
    """)
    rows = cur.fetchall()
    cur.close(); db.close()
    output = io.StringIO()
    if rows:
        output.write(','.join(rows[0].keys()) + '\n')
        for row in rows:
            output.write(','.join(str(v) for v in row.values()) + '\n')
    response = make_response(output.getvalue())
    response.headers['Content-Disposition'] = 'attachment; filename=appointments.csv'
    response.headers['Content-Type'] = 'text/csv'
    return response

# ─── DOCTORS LIST ──────────────────────────────────────────────────────────────
@app.route('/doctors')
@login_required
@role_required('Admin')
def doctors():
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT d.*, dept.dept_name, u.email,
               COALESCE(AVG(r.rating),0) as avg_rating,
               COUNT(DISTINCT a.appt_id) as total_appts
        FROM doctors d
        JOIN departments dept ON d.dept_id=dept.dept_id
        JOIN users u ON d.user_id=u.user_id
        LEFT JOIN doctor_ratings r ON d.doctor_id=r.doctor_id
        LEFT JOIN appointments a ON d.doctor_id=a.doctor_id
        GROUP BY d.doctor_id ORDER BY d.full_name
    """)
    doc_list = cur.fetchall()
    cur.close(); db.close()
    return render_template('hms_doctors.html', doctors=doc_list)
# ─── ADD NEW DOCTOR (Admin only) ──────────────────────────────────────────────
@app.route('/doctors/add', methods=['GET', 'POST'])
@login_required
@role_required('Admin')
def add_doctor():
    db = get_db()
    cur = db.cursor(dictionary=True)
    
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm_password']
        full_name = request.form['full_name']
        specialization = request.form['specialization']
        dept_id = request.form['dept_id']
        max_patients = request.form.get('max_patients', 20)
        
        # Validate passwords
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return redirect(url_for('add_doctor'))
        
        # Check if username already exists
        cur.execute("SELECT user_id FROM users WHERE username = %s", (username,))
        if cur.fetchone():
            flash('Username already exists. Choose another.', 'danger')
            return redirect(url_for('add_doctor'))
        
        # Hash the password
        hashed = generate_password_hash(password)
        
        try:
            # Insert into users table (role_id=2 for Doctor)
            cur.execute("""
                INSERT INTO users (username, email, password_hash, role_id)
                VALUES (%s, %s, %s, 2)
            """, (username, email, hashed))
            user_id = cur.lastrowid
            
            # Insert into doctors table
            cur.execute("""
                INSERT INTO doctors (user_id, dept_id, full_name, specialization, max_patients_per_day)
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, dept_id, full_name, specialization, max_patients))
            
            db.commit()
            flash(f'Doctor {full_name} added successfully! They can now log in.', 'success')
            return redirect(url_for('doctors'))
            
        except Exception as e:
            db.rollback()
            flash(f'Error: {e}', 'danger')
            return redirect(url_for('add_doctor'))
        finally:
            cur.close()
            db.close()
    
    # GET request: fetch departments for the dropdown
    cur.execute("SELECT dept_id, dept_name FROM departments")
    departments = cur.fetchall()
    cur.close()
    db.close()
    
    return render_template('hms_add_doctor.html', departments=departments)
# ─── SEARCH ────────────────────────────────────────────────────────────────────
@app.route('/search')
@login_required
def search():
    q = request.args.get('q', '')
    db = get_db(); cur = db.cursor(dictionary=True)
    cur.execute("""
        SELECT patient_id, full_name, age, gender, phone, blood_group
        FROM patients WHERE full_name LIKE %s OR phone LIKE %s
    """, (f'%{q}%', f'%{q}%'))
    patients = cur.fetchall()
    cur.close(); db.close()
    return jsonify(patients)

if __name__ == '__main__':
    app.run(debug=True, port=5000)