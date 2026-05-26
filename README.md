# 🏥 MediTrack — Advanced Healthcare Management System

> **4th Semester Advanced Database Project** > A robust, full-stack web application designed to explore complex database operations, relational data integrity, and multi-role enterprise workflows.

---

## 🚀 Project Overview

MediTrack bridges the gap between complex database systems and seamless user experiences. Instead of just managing raw datasets, this application implements strict business logic, data constraints, and secure role-based environments to mirror a real-world healthcare center.

---

## 🛠️ Tech Stack & Architecture

| Layer | Technology Used | Description |
| :--- | :--- | :--- |
| **Backend Framework** | 🐍 **Python (Flask)** | Handles routing, session security, and business logic execution. |
| **Database Engine** | 🗄️ **MySQL** | Architected with **13 normalized tables** managing relational links. |
| **Frontend UI** | 🌐 **HTML5 / CSS3 / JavaScript** | Tailored dashboards with responsive styling and data visualizations. |
| **Authentication** | 🔐 **Werkzeug** | Implements secure, hashed password storage and role verification. |

---

## 📊 Database Design & Integrity Constraints

The foundation of MediTrack is a highly structured database schema built to enforce strict data validation directly at the engine level:
* **13 Normalized Entities:** Users, Roles, Doctors, Patients, Appointments, Medicines, Prescriptions, Lab Tests, Billing, Notifications, Departments, Ratings, and Inventory.
* **Operational Logic:** Enforced using **Stored Procedures**, **Views**, and automated **Triggers** (such as updating active inventory balances).
* **Referential Integrity:** Structured completely with explicit Foreign Key constraints and cascading rules to prevent orphaned data records.

---

## 🖥️ System Features & Role-Based Workflows

### 👑 1. Admin Command Center
* **Live Analytics:** Visual charts mapping out patient department distributions.
* **Inventory Control:** Complete oversight of medications with automated ⚠️ **Low Stock Alerts** when counts fall below a critical threshold.
* **User Management:** Central control over patient records and doctor assignments.

### 🩺 2. Doctor Dashboard
* **Schedule Insights:** A clear, live daily calendar showing pending and scheduled appointments.
* **Task Automation:** Quick one-click "Mark as Complete" task workflows.
* **Clinical Records:** Instant lookup of patient medical history, lab orders, and digital prescriptions.

### 👤 3. Patient Portal
* **Easy Booking:** Intuitive appointment scheduling and rescheduling module.
* **Health Tracking:** Real-time visibility into recent digital prescriptions and pending lab test orders.
* **Billing System:** Clear, transparent fee invoices and payment status updates.

---


## 📚 Key Engineering Takeaways

* **Relational Database Mastery:** Solidified practical understanding of table normalization ($1\text{st}, 2\text{nd}, 3\text{rd}\text{ NF}$) and advanced SQL Joins.
* **Full-Stack Data Integration:** Successfully linked a relational database instance to a live web application using object-relational styling.
* **Route & Logic Protection:** Created safe environments by deploying decorator-based session checks across user types.
