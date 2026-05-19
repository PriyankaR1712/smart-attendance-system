import os
import sqlite3

# Path to the database file (../db/attendance.db)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "db", "attendance.db")


def create_connection():
    """Create a database connection to the SQLite database."""
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        print(f"✅ Connected to database at: {DB_PATH}")
    except sqlite3.Error as e:
        print("❌ Error connecting to database:", e)
    return conn


def create_tables(conn):
    """Create students and attendance tables."""
    cursor = conn.cursor()

    # Create students table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_no TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            class TEXT,
            qr_code TEXT
        );
        """
    )

    # Create attendance table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            subject TEXT,
            status TEXT CHECK(status IN ('Present', 'Absent', 'Late')) DEFAULT 'Present',
            FOREIGN KEY (student_id) REFERENCES students(student_id)
        );
        """
    )

    conn.commit()
    print("✅ Tables created (students, attendance).")


def main():
    # Ensure db folder exists
    db_dir = os.path.join(BASE_DIR, "db")
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print(f"📁 Created folder: {db_dir}")

    conn = create_connection()
    if conn is not None:
        create_tables(conn)
        conn.close()
        print("✅ Database initialization complete.")
    else:
        print("❌ Failed to create database connection.")


if __name__ == "__main__":
    main()
