import cv2
from student_manager import get_connection
from attendance_taker import mark_attendance  # reuse same function

print("DEBUG: qr_attendance.py loaded")  # This should ALWAYS print when you run the file


def get_student_by_roll(roll_no):
    """Fetch student details from DB using roll number."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT student_id, roll_no, name, class FROM students WHERE roll_no = ?;",
        (roll_no,),
    )
    row = cursor.fetchone()

    conn.close()
    return row  # None if not found


def start_qr_attendance(subject):
    print(f"DEBUG: start_qr_attendance() called with subject = {subject}")

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam.")
        return

    detector = cv2.QRCodeDetector()

    print("\n📸 QR Attendance mode ON")
    print("👉 Show the student's QR code to the camera.")
    print("👉 Press 'q' to quit.\n")

    # Avoid double marking in same session
    marked_in_session = set()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame.")
            break

        # Detect and decode QR codes
        retval, decoded_infos, points, _ = detector.detectAndDecodeMulti(frame)

        if points is not None and retval > 0:
            for i, qr_data in enumerate(decoded_infos):
                if not qr_data:
                    continue

                pts = points[i].astype(int)

                # Draw polygon around QR
                for j in range(4):
                    pt1 = (pts[j][0], pts[j][1])
                    pt2 = (pts[(j + 1) % 4][0], pts[(j + 1) % 4][1])
                    cv2.line(frame, pt1, pt2, (0, 255, 255), 2)

                x, y = pts[0]
                cv2.putText(
                    frame,
                    qr_data,
                    (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 255),
                    2,
                )

                qr_data = qr_data.strip()
                if qr_data.startswith("ROLL:"):
                    roll_no = qr_data.split(":", 1)[1]

                    student = get_student_by_roll(roll_no)
                    if student:
                        student_id, roll, name, student_class = student

                        if student_id not in marked_in_session:
                            success = mark_attendance(student_id, subject)
                            if success:
                                print(f"✅ Marked Present via QR: {name} ({roll}) for {subject}")
                            else:
                                print(
                                    f"ℹ️ Already marked today: {name} ({roll}) for {subject}"
                                )
                            marked_in_session.add(student_id)
                    else:
                        print(f"❌ No student found for roll no from QR: {roll_no}")

        cv2.imshow("QR Attendance - Press 'q' to quit", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            print("\n⏹ QR attendance session ended by user.")
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    print("DEBUG: inside main block of qr_attendance.py")
    subject = "OS"  # hard-coded subject so we don't depend on input()
    print(f"DEBUG: Starting QR attendance for subject = {subject}")
    start_qr_attendance(subject)

