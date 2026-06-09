import sqlite3

def connect():
    conn = sqlite3.connect(
        "employees.db",
        timeout=30,
        check_same_thread=False
    )
    
    conn.execute("PRAGMA journal_mode=WAL;")
    return conn

def create_tables():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        id TEXT PRIMARY KEY,
        name TEXT,
        department TEXT,
        qr_path TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attendance (
        id TEXT,
        name TEXT,
        timestamp TEXT,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()

def add_employee(emp_id, name, dept, qr_path=None):
    conn = connect()  # use the same connect() function
    cursor = conn.cursor()

    # Check if employee already exists
    cursor.execute("SELECT id FROM employees WHERE id = ?", (emp_id,))
    if cursor.fetchone():
        print(f"Employee with ID {emp_id} already exists.")
        conn.close()
        return  # skip insert

    # Insert new employee
    cursor.execute(
        "INSERT INTO employees (id, name, department, qr_path) VALUES (?, ?, ?, ?)",  # match column name
        (emp_id, name, dept, qr_path)
    )
    conn.commit()
    conn.close()

def log_attendance(emp_id, name, timestamp, status="Present"):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO attendance (id, name, timestamp, status) VALUES (?, ?, ?, ?)",
        (emp_id, name, timestamp, status)
    )
    conn.commit()
    conn.close()

def get_employee(emp_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE id=?", (emp_id,))
    result = cursor.fetchone()
    conn.close()
    return result

def already_checked_in(emp_id, date):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM attendance 
    WHERE id=? AND DATE(timestamp)=?
    """, (emp_id, date))

    result = cursor.fetchone()
    conn.close()
    return result