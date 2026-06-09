import json
import os
import streamlit as st
import sqlite3
import pandas as pd
import winsound
import io
from datetime import datetime
from database import create_tables, add_employee, get_employee, log_attendance, already_checked_in
from utils import generate_qr
from id_card import generate_id_card
from scanner import list_cameras, scan_qr_streamlit

st.set_page_config(page_title="VRC Attendance System", layout="wide")
create_tables()

def load_layout():
    if os.path.exists("layout.json"):
        with open("layout.json", "r") as f:
            return json.load(f)
    return {
        "photo_x": 400, "photo_y": 350,
        "qr_x": 400, "qr_y": 850,
        "name_y": 700, "dept_y": 780, "id_y": 1080,
        "text_x": 400
    }

def save_layout(layout):
    with open("layout.json", "w") as f:
        json.dump(layout, f)

def get_next_emp_number():
    """Calculates the next ID number based on current DB count"""
    conn = sqlite3.connect("employees.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM employees")
    count = cursor.fetchone()[0]
    conn.close()
    return count + 1

layout = load_layout()

st.sidebar.title("VRC Management")
menu = ["Add Employee", "Scan Attendance", "View Records"]
choice = st.sidebar.selectbox("Navigation", menu)

with st.sidebar.expander("Developer Settings"):
    st.subheader("Templates")
    # Ensure the template folder exists
    os.makedirs("template", exist_ok=True)
    
    f_temp = st.file_uploader("Upload FRONT Template", type=["png", "jpg"])
    b_temp = st.file_uploader("Upload BACK Template", type=["png", "jpg"])

    if f_temp:
        with open("template/template_front.png", "wb") as f: f.write(f_temp.read())
        st.success("Front Template Saved")
    if b_temp:
        with open("template/template_back.png", "wb") as f: f.write(b_temp.read())
        st.success("Back Template Saved")


if choice == "Add Employee":
    st.title("Employee Registration")
    
    col_in, col_res = st.columns([1, 1.2])

    with col_in:
        name = st.text_input("Full Name (e.g. John Doe)")
        dept = st.selectbox("Department", ["IT", "HR", "FINANCE", "OPERATIONS", "MARKETING", "LOGISTICS"])
        photo = st.file_uploader("Upload Profile Photo", type=["jpg", "png"])

        short_dept = dept[:3].upper()

        next_val = get_next_emp_number()
        generated_id = f"ID-VRC-emp-{next_val:03d}-{short_dept}"
        
        st.info(f"System Assigned ID: **{generated_id}**")

        if st.button("Generate ID and Register", use_container_width=True):
            if name:
                add_employee(generated_id, name, dept)

                photo_path = None
                if photo:
                    os.makedirs("photos", exist_ok=True)
                    photo_path = f"photos/{generated_id}.png"
                    with open(photo_path, "wb") as f: f.write(photo.read())

                qr_path = generate_qr(generated_id)
                front_p, back_p, pdf_p = generate_id_card(generated_id, name, short_dept, qr_path, photo_path, layout)

                if front_p:
                    st.success(f"Successfully Registered {name}!")
                    with col_res:
                        st.subheader("Final ID Preview")
                        if front_p:
                            st.image(front_p, use_container_width=True)
                        if back_p:
                            st.image(back_p, use_container_width=True)
                        if pdf_p:
                            with open(pdf_p, "rb") as f:
                                st.download_button("Download PDF", f, file_name=f"{generated_id}.pdf")
                    winsound.Beep(1000, 200)
            else:
                st.error("Please enter a name first.")

elif choice == "Scan Attendance":
    st.title("Attendance Scanner")
    method = st.radio("Scanner Mode", ["Camera", "Manual Entry / USB"], horizontal=True)
    
    if method == "Camera":
        cams = list_cameras()
        if cams:
            selected_cam = st.selectbox("Select Camera", cams)
            stframe = st.empty()
            if st.button("Start Scanning"):
                camera_index = cams.index(selected_cam)
                result = scan_qr_streamlit(camera_index, stframe)
                if result:
                    name, time_now = result
                    st.balloons()
                    st.success(f"{name} checked in at {time_now}")
        else:
            st.error("No camera found.")
    else:
        manual_id = st.text_input("Enter ID or Use USB Scanner")
        if st.button("Submit Attendance"):
            emp = get_employee(manual_id)
            if emp:
                name = emp[1]
                now = datetime.now()
                timestamp_str = now.strftime("%Y-%m-%d %H:%M:%S")
                today = now.strftime("%Y-%m-%d")
                
                status = "Present"
                if now.time() > datetime.strptime("09:30:00", "%H:%M:%S").time():
                    status = "Late"
                    winsound.Beep(500, 1000) # Low long beep for late
                else:
                    winsound.Beep(1000, 400) # Normal beep


                if already_checked_in(manual_id, today):
                    st.warning("Already checked in today.")
                else:
                    log_attendance(manual_id, name, timestamp_str, status)
                    if status == "Late":
                        st.error(f"Welcome, {name}! (Marked as LATE)")
                    else:
                        st.success(f"Welcome, {name}!")
            else:
                st.error("Invalid Employee ID.")
            

elif choice == "View Records":
    st.title("Attendance Records")
    
    conn = sqlite3.connect("employees.db")
    df = pd.read_sql_query("SELECT * FROM attendance ORDER BY timestamp DESC", conn)
    conn.close()

    # Search Bar
    search = st.text_input("Search records by name...", "")
    if search:
        df = df[df['name'].str.contains(search, case=False, na=False)]

    

    if not df.empty:
        st.dataframe(df, use_container_width=True)
        
        # Excel Export
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine='xlsxwriter') as writer:
            df.to_excel(writer, index=False)
        st.download_button("Export to Excel", buffer.getvalue(), "attendance.xlsx", "application/vnd.ms-excel")

        # Danger Zone
        st.divider()
        with st.expander("Danger Zone (Clear Records)"):
            confirm = st.checkbox("Confirm deletion of all logs")
            if st.button("Clear All Records", type="primary", disabled=not confirm):
                conn = sqlite3.connect("employees.db")
                conn.execute("DELETE FROM attendance")
                conn.commit()
                conn.close()
                st.rerun()
    else:
        st.info("No records to display.")