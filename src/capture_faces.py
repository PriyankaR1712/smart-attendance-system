import os
import cv2
from student_manager import get_connection

# Base directory (SmartAttendance)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")


def get_student_by_roll(roll_no):
    """Fetch student details from DB using roll number."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT student_id, roll_no, name, class FROM students WHERE roll_no = ?;", (roll_no,))
    row = cursor.fetchone()

    conn.close()
    return row  # None if not found, else (student_id, roll_no, name, class)


def capture_faces_for_student(roll_no, num_images=30):
    # Ensure dataset folder exists
    if not os.path.exists(DATASET_DIR):
        os.makedirs(DATASET_DIR)
        print(f"📁 Created dataset folder at: {DATASET_DIR}")

    # Get student from DB
    student = get_student_by_roll(roll_no)
    if student is None:
        print("❌ No student found with this roll number. Please add the student first.")
        return

    student_id, roll_no, name, student_class = student
    print(f"✅ Found student: {name} ({roll_no}) | Class: {student_class}")

    # Create folder for this student
    student_folder = os.path.join(DATASET_DIR, str(student_id))
    if not os.path.exists(student_folder):
        os.makedirs(student_folder)
        print(f"📁 Created folder for student images: {student_folder}")
    else:
        print(f"ℹ️ Using existing folder: {student_folder}")

    # Initialize webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Could not open webcam.")
        return

    print("\n📸 Starting face capture...")
    print("👉 Look at the camera. Images will be captured automatically.")
    print("👉 Press 'q' to quit early.\n")

    count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame from camera.")
            break

        # Show video feed
        cv2.imshow("Face Capture - Press 'q' to quit", frame)

        # Every few frames, save an image
        # (This is simple; later we can do face detection before saving)
        if count < num_images:
            img_name = f"image_{count+1:02d}.jpg"
            img_path = os.path.join(student_folder, img_name)
            cv2.imwrite(img_path, frame)
            count += 1
            print(f"✅ Saved {img_name}")

        # Stop conditions
        if count >= num_images:
            print("\n✅ Finished capturing images.")
            break

        # If user presses 'q', exit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("\n⏹ Capture stopped by user.")
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    roll_no_input = input("Enter roll number of student to capture faces for: ")
    capture_faces_for_student(roll_no_input)
