import os
import cv2
from datetime import datetime
from student_manager import get_connection

# Base paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
MODEL_PATH = os.path.join(MODELS_DIR, "face_model.xml")

FACE_CASCADE_PATH = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")


def get_student_by_id(student_id):
    """Fetch student details from DB using student_id."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT student_id, roll_no, name, class FROM students WHERE student_id = ?;", (student_id,))
    row = cursor.fetchone()

    conn.close()
    return row  # None if not found


def mark_attendance(student_id, subject):
    """Insert attendance only if not already marked for today+subject."""
    conn = get_connection()
    cursor = conn.cursor()

    today = datetime.now().strftime("%Y-%m-%d")
    current_time = datetime.now().strftime("%H:%M:%S")

    # Check if already present
    cursor.execute("""
        SELECT id FROM attendance
        WHERE student_id = ? AND date = ? AND subject = ?;
    """, (student_id, today, subject))

    result = cursor.fetchone()

    if result:
        # Already marked
        conn.close()
        return False
    else:
        cursor.execute("""
            INSERT INTO attendance (student_id, date, time, subject, status)
            VALUES (?, ?, ?, ?, 'Present');
        """, (student_id, today, current_time, subject))
        conn.commit()
        conn.close()
        return True


def start_attendance(subject):
    # Check model exists
    if not os.path.exists(MODEL_PATH):
        print("❌ Model file not found. Run train_faces.py first.")
        return

    # Load face recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_PATH)

    # Load face detector
    face_cascade = cv2.CascadeClassifier(FACE_CASCADE_PATH)

    # Start webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam.")
        return

    print("\n📸 Starting attendance system...")
    print("👉 Press 'q' to stop.\n")

    # Keep track of students already marked in this session (avoid spamming DB)
    marked_in_session = set()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame.")
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(100, 100)
        )

        for (x, y, w, h) in faces:
            face_roi = gray[y:y + h, x:x + w]

            # Predict using recognizer
            label, confidence = recognizer.predict(face_roi)

            # Lower confidence = better match. Threshold ~ 70 is common.
            if confidence < 70:
                student = get_student_by_id(label)
                if student:
                    student_id, roll_no, name, student_class = student

                    # Draw green rectangle for known face
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(frame, f"{name} ({roll_no})", (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                    if student_id not in marked_in_session:
                        success = mark_attendance(student_id, subject)
                        if success:
                            print(f"✅ Marked Present: {name} ({roll_no}) for subject {subject}")
                        else:
                            print(f"ℹ️ Already marked today: {name} ({roll_no}) for subject {subject}")

                        marked_in_session.add(student_id)
                else:
                    # Just in case label has no matching student in DB
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
                    cv2.putText(frame, "Unknown(DB)", (x, y - 10),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            else:
                # Unknown face
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 0, 255), 2)
                cv2.putText(frame, "Unknown", (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        # Show the frame
        cv2.imshow("Smart Attendance - Press 'q' to quit", frame)

        # Exit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n⏹ Attendance session ended by user.")
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    subject_input = input("Enter subject name (e.g., OS, ML, CN): ")
    start_attendance(subject_input)

