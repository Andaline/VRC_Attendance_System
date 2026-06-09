import cv2
from pyzbar.pyzbar import decode, ZBarSymbol
from datetime import datetime
from database import get_employee, log_attendance, already_checked_in
import time
import winsound


def list_cameras(max_index=5):
    available = []
    for i in range(max_index):
        cap = cv2.VideoCapture(i)
        success, _ = cap.read()
        if success:
            available.append(i)
        cap.release()
    return available


def beep_success():
    winsound.Beep(1200, 200)

def beep_error():
    winsound.Beep(400, 300)


# ------------------ STREAMLIT QR SCANNER ------------------ #

def scan_qr_streamlit(camera_index=0, stframe=None):
    cap = cv2.VideoCapture(camera_index)

    last_scanned = None
    last_time = 0

    try:
        for _ in range(500):
            success, frame = cap.read()

            if not success or frame is None:
                continue

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # 🔥 ONLY QR CODES
            qrcodes = decode(gray, symbols=[ZBarSymbol.QRCODE])

            status_text = "Scanning QR..."
            color = (255, 255, 0)

            for qr in qrcodes:
                x, y, w, h = qr.rect

                # Draw box
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

                emp_id = qr.data.decode('utf-8')
                current_time = time.time()

                # Cooldown logic
                cooldown = 3 - (current_time - last_time)

                if emp_id == last_scanned and cooldown > 0:
                    status_text = f"Cooldown: {cooldown:.1f}s"
                    color = (0, 255, 255)
                    continue

                last_scanned = emp_id
                last_time = current_time

                employee = get_employee(emp_id)

                if employee:
                    name = employee[1]
                    time_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    today = datetime.now().strftime("%Y-%m-%d")

                    if already_checked_in(emp_id, today):
                        status_text = "Already checked in"
                        color = (0, 0, 255)
                        beep_error()

                        #RED FLASH
                        overlay = frame.copy()
                        overlay[:] = (0, 0, 255)
                        frame = cv2.addWeighted(overlay, 0.3, frame, 0.7, 0)

                    else:
                        log_attendance(emp_id, name, time_now)

                        status_text = f"{name} checked in!"
                        color = (0, 255, 0)
                        beep_success()

                        #GREEN FLASH
                        overlay = frame.copy()
                        overlay[:] = (0, 255, 0)
                        frame = cv2.addWeighted(overlay, 0.3, frame, 0.7, 0)

                        # 🧾 SHOW DETAILS
                        cv2.putText(frame, f"Name: {name}", (10, 80),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255,255,255), 2)

                        cv2.putText(frame, f"Time: {time_now}", (10, 110),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)

                        if stframe:
                            stframe.image(frame, channels="BGR")

                        cap.release()
                        return name, time_now

                else:
                    status_text = "Unknown ID"
                    color = (0, 0, 255)
                    beep_error()

            # Status text
            cv2.putText(frame, status_text, (10, 40),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

            cv2.putText(frame, "Show QR clearly to camera", (10, 140),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200,200,200), 2)

            if stframe:
                stframe.image(frame, channels="BGR")

        return None

    finally:
        cap.release()