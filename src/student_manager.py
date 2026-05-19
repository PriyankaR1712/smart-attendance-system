import os
import sqlite3

# Same DB path logic as before
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "db", "attendance.db")


def get_connection():
    """Connect to the SQLite database."""
    try:
        conn = sqlite3.connect(DB_PATH)
        return conn
    except sqlite3.Error as e:
        print("❌ Error:", e)
        return None


# ---------------------
#  ADD STUDENT
# ---------------------
def add_student(roll_no, name, student_class):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO students (roll_no, name, class)
            VALUES (?, ?, ?);
        """, (roll_no, name, student_class))

        conn.commit()
        print(f"✅ Student {name} added successfully!")

    except sqlite3.IntegrityError:
        print("❌ Roll number already exists!")
    finally:
        conn.close()


# ---------------------
#  LIST STUDENTS
# ---------------------
def list_students():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students;")
    rows = cursor.fetchall()

    print("\n📌 Current Students in Database:")
    print("---------------------------------")
    for row in rows:
        print(f"ID: {row[0]} | Roll No: {row[1]} | Name: {row[2]} | Class: {row[3]}")
    print("---------------------------------")

    conn.close()


# ---------------------
# TESTING
# ---------------------
if __name__ == "__main__":
    print("➡️ Adding sample students...\n")

    add_student("21CS001", "Priya", "CSE-A")
    add_student("21CS002", "Ananya", "CSE-A")

    list_students()
