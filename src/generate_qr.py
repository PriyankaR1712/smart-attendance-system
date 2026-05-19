import os
import qrcode
from student_manager import get_connection

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QR_DIR = os.path.join(BASE_DIR, "qr_codes")


def get_student_by_roll(roll_no):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT student_id, roll_no, name, class, qr_code FROM students WHERE roll_no = ?;", (roll_no,))
    row = cursor.fetchone()

    conn.close()
    return row


def update_qr_in_db(student_id, qr_filename):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE students SET qr_code = ? WHERE student_id = ?;",
        (qr_filename, student_id)
    )
    conn.commit()
    conn.close()


def generate_qr_for_student(roll_no):
    # Make sure qr_codes folder exists
    if not os.path.exists(QR_DIR):
        os.makedirs(QR_DIR)
        print(f"📁 Created folder: {QR_DIR}")

    student = get_student_by_roll(roll_no)
    if not student:
        print("❌ No student found with this roll number.")
        return

    student_id, roll_no, name, student_class, old_qr = student
    print(f"✅ Found student: {name} ({roll_no}) | Class: {student_class}")

    # Data we store inside QR
    # You can store just roll_no, or "ROLL:<roll>" etc.
    qr_data = f"ROLL:{roll_no}"

    # File path to save QR image
    qr_filename = f"{roll_no}.png"
    qr_path = os.path.join(QR_DIR, qr_filename)

    # Generate QR image
    img = qrcode.make(qr_data)
    img.save(qr_path)

    # Save filename to DB
    update_qr_in_db(student_id, qr_filename)

    print(f"✅ QR generated and saved at: {qr_path}")
    print(f"✅ QR filename stored in DB for student_id {student_id}")


def generate_qr_for_all_students():
    # Generate QR for every student in DB (useful later)
    if not os.path.exists(QR_DIR):
        os.makedirs(QR_DIR)
        print(f"📁 Created folder: {QR_DIR}")

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT student_id, roll_no, name FROM students;")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("❌ No students found in database.")
        return

    for student_id, roll_no, name in rows:
        qr_data = f"ROLL:{roll_no}"
        qr_filename = f"{roll_no}.png"
        qr_path = os.path.join(QR_DIR, qr_filename)

        img = qrcode.make(qr_data)
        img.save(qr_path)
        update_qr_in_db(student_id, qr_filename)

        print(f"✅ [{roll_no}] {name} → {qr_path}")


if __name__ == "__main__":
    print("1. Generate QR for single student (by roll no)")
    print("2. Generate QR for ALL students")
    choice = input("Enter choice (1/2): ").strip()

    if choice == "1":
        rn = input("Enter roll number: ").strip()
        generate_qr_for_student(rn)
    elif choice == "2":
        generate_qr_for_all_students()
    else:
        print("❌ Invalid choice.")
