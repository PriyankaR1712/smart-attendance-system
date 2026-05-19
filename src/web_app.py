from flask import Flask, render_template, request
from student_manager import get_connection

app = Flask(__name__, template_folder="templates")


def fetch_attendance(date=None, subject=None, roll_no=None):
    conn = get_connection()
    cursor = conn.cursor()

    base_query = """
        SELECT a.id, s.roll_no, s.name, s.class,
               a.date, a.time, a.subject, a.status
        FROM attendance a
        JOIN students s ON a.student_id = s.student_id
        WHERE 1 = 1
    """
    params = []

    if date:
        base_query += " AND a.date = ?"
        params.append(date)

    if subject:
        base_query += " AND a.subject = ?"
        params.append(subject)

    if roll_no:
        base_query += " AND s.roll_no = ?"
        params.append(roll_no)

    base_query += " ORDER BY a.date DESC, a.time DESC;"

    cursor.execute(base_query, tuple(params))
    rows = cursor.fetchall()
    conn.close()
    return rows


@app.route("/")
def home():
    return "<p>Go to <a href='/attendance'>/attendance</a> to view records.</p>"


@app.route("/attendance")
def attendance():
    # Get filters from query parameters
    date = request.args.get("date", "").strip() or None
    subject = request.args.get("subject", "").strip() or None
    roll_no = request.args.get("roll_no", "").strip() or None

    records = fetch_attendance(date=date, subject=subject, roll_no=roll_no)

    return render_template(
        "attendance.html",
        records=records,
        filter_date=date or "",
        filter_subject=subject or "",
        filter_roll=roll_no or "",
    )


if __name__ == "__main__":
    # debug=True is fine for dev mode
    app.run(debug=True)
