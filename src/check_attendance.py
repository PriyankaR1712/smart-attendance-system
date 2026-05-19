from student_manager import get_connection

def show_attendance():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT a.id, s.roll_no, s.name, a.date, a.time, a.subject, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id;
    """)

    rows = cursor.fetchall()
    for row in rows:
        print(row)

    conn.close()


if __name__ == "__main__":
    show_attendance()
