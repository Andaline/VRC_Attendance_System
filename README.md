# VRC Attendance System

## Overview

The **VRC Attendance System** is a Streamlit-based employee management and attendance tracking application. It allows administrators to register employees, generate ID cards with QR codes, scan attendance using a camera or USB scanner, and view or export attendance records.

---

## Features

### Employee Registration

* Register employees with their:

  * Full name
  * Department
  * Profile photo
* Automatically generates unique employee IDs in the format:

```
ID-VRC-emp-001-IT
ID-VRC-emp-002-HR
```

* Creates QR codes for each employee.
* Generates printable front and back ID cards.
* Provides PDF download of ID cards.

---

### Attendance Tracking

#### Camera-Based QR Scanning

* Detects available cameras.
* Scans employee QR codes.
* Automatically records attendance.

#### Manual Entry / USB Scanner

* Allows typing employee IDs or using barcode scanners.

* Prevents duplicate check-ins on the same day.

* Marks employees as:

* **Present** (before 09:30 AM)

* **Late** (after 09:30 AM)

* Plays different beep sounds depending on attendance status.

---

### Attendance Records

* Displays attendance logs.
* Search records by employee name.
* Sort records by timestamp.
* Export records to Excel format.
* Clear all attendance logs (with confirmation).

---

## Project Structure

```
VRC_Attendance_System/
│
├── app.py                 # Main Streamlit application
├── database.py            # Database functions
├── utils.py               # QR code generation utilities
├── id_card.py             # ID card creation functions
├── scanner.py             # QR code scanner functions
├── employees.db           # SQLite database
├── layout.json            # ID card element positions
│
├── photos/                # Employee photos
├── qr_codes/              # Generated QR codes
├── cards/                 # Generated ID cards and PDFs
└── template/
    ├── template_front.png
    └── template_back.png
```

---

## Requirements

Install the required packages:

```bash
pip install streamlit pandas xlsxwriter pillow qrcode opencv-python pyzbar reportlab
```

---

## Running the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

The application will open in your browser.

---

## Navigation

### Add Employee

Used for:

* Registering employees.
* Uploading profile photos.
* Generating QR codes.
* Creating ID cards.

### Scan Attendance

Supports:

* Camera scanning.
* Manual ID entry.
* USB barcode scanners.

### View Records

Allows:

* Viewing attendance history.
* Searching records.
* Exporting data to Excel.
* Clearing attendance logs.

---

## Database

### Employees Table

Stores:

| Field       |
| ----------- |
| employee_id |
| name        |
| department  |

### Attendance Table

Stores:

| Field       |
| ----------- |
| employee_id |
| name        |
| timestamp   |
| status      |

---

## Developer Settings

Administrators can upload custom card templates:

* Front template image
* Back template image

These are saved in:

```
template/template_front.png
template/template_back.png
```

---

## Attendance Status Logic

| Time            | Status  |
| --------------- | ------- |
| Before 09:30 AM | Present |
| After 09:30 AM  | Late    |

Duplicate attendance for the same day is automatically blocked.

---

## Technologies Used

* Python
* Streamlit
* SQLite
* Pandas
* OpenCV
* QR Code Generation
* ReportLab
* XlsxWriter

---

## Future Improvements

* Employee management (edit/delete employees).
* Multiple attendance sessions (check-in/check-out).
* Dashboard with charts and analytics.
* Face recognition integration.
* Email attendance reports.
* Role-based login system.
* Cloud database support (MySQL/PostgreSQL).
* Multi-branch support.

---

## Author

VRC Attendance System

A QR-code-based employee attendance and ID card management solution built with Python and Streamlit.
