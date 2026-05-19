import tkinter as tk
from tkinter import messagebox, scrolledtext

# Import our existing functions
from student_manager import add_student, get_connection
from capture_faces import capture_faces_for_student
from train_faces import train_and_save_model
from attendance_taker import start_attendance

# QR attendance is optional – app still works even if file missing
try:
    from qr_attendance import start_qr_attendance
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False


def fetch_students_as_text():
    """Return a string listing all students in the DB."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT student_id, roll_no, name, class FROM students;")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        return "No students in database."

    lines = []
    for sid, roll, name, cls in rows:
        lines.append(f"ID: {sid} | Roll: {roll} | Name: {name} | Class: {cls}")
    return "\n".join(lines)


def main():
    root = tk.Tk()
    root.title("Smart Attendance System")
    root.minsize(800, 450)

    # ----------------- Aesthetic Theme -----------------
    bg_color = "#F5F5FA"       # light lavender/grey
    frame_color = "#FFFFFF"    # clean white
    accent_color = "#B39DDB"   # soft purple
    button_color = "#D1C4E9"   # pastel purple
    text_color = "#4A148C"     # deep purple text
    font_title = ("Segoe UI", 20, "bold")
    font_label = ("Segoe UI", 11)
    font_button = ("Segoe UI", 11, "bold")

    root.configure(bg=bg_color)

    # Center the window a bit (not perfect but nicer)
    try:
        root.update_idletasks()
        w = 900
        h = 500
        ws = root.winfo_screenwidth()
        hs = root.winfo_screenheight()
        x = int((ws / 2) - (w / 2))
        y = int((hs / 2) - (h / 2))
        root.geometry(f"{w}x{h}+{x}+{y}")
    except Exception:
        pass

    # ----------------- Title -----------------
    title_label = tk.Label(
        root,
        text="Smart Attendance System",
        font=font_title,
        fg=text_color,
        bg=bg_color,
        pady=10
    )
    title_label.pack()

    # ----------------- Frames as "cards" -----------------
    top_frame = tk.Frame(root, bg=frame_color, padx=20, pady=20)
    top_frame.pack(fill="x", padx=25, pady=10)

    mid_frame = tk.Frame(root, bg=frame_color, padx=20, pady=20)
    mid_frame.pack(fill="x", padx=25, pady=10)

    bottom_frame = tk.Frame(root, bg=frame_color, padx=20, pady=20)
    bottom_frame.pack(fill="both", expand=True, padx=25, pady=10)

    # ----------------- Labels & Inputs -----------------
    tk.Label(top_frame, text="Roll No:", bg=frame_color, fg=text_color, font=font_label).grid(row=0, column=0, sticky="w")
    entry_roll = tk.Entry(top_frame, width=20, relief="flat", bg="#EFEFFD")
    entry_roll.grid(row=0, column=1, padx=8, pady=5)

    tk.Label(top_frame, text="Name:", bg=frame_color, fg=text_color, font=font_label).grid(row=0, column=2, sticky="w")
    entry_name = tk.Entry(top_frame, width=20, relief="flat", bg="#EFEFFD")
    entry_name.grid(row=0, column=3, padx=8, pady=5)

    tk.Label(top_frame, text="Class:", bg=frame_color, fg=text_color, font=font_label).grid(row=0, column=4, sticky="w")
    entry_class = tk.Entry(top_frame, width=15, relief="flat", bg="#EFEFFD")
    entry_class.grid(row=0, column=5, padx=8, pady=5)

    tk.Label(mid_frame, text="Subject:", bg=frame_color, fg=text_color, font=font_label).grid(row=0, column=0, sticky="w")
    entry_subject = tk.Entry(mid_frame, width=20, relief="flat", bg="#EFEFFD")
    entry_subject.grid(row=0, column=1, padx=8, pady=5)

    # ----------------- Log Output -----------------
    tk.Label(bottom_frame, text="Log Output:", bg=frame_color, fg=text_color, font=font_label).pack(anchor="w")
    log_box = scrolledtext.ScrolledText(
        bottom_frame,
        height=10,
        wrap=tk.WORD,
        font=("Consolas", 10),
        bg="#F3E5F5",
        fg="#4A148C",
        relief="flat",
        borderwidth=5
    )
    log_box.pack(fill="both", expand=True, pady=5)

    def log(msg):
        log_box.insert(tk.END, msg + "\n")
        log_box.see(tk.END)

    # ----------------- Hover effect for buttons -----------------
    def on_enter(e):
        e.widget["background"] = accent_color
        e.widget["fg"] = "white"

    def on_leave(e):
        e.widget["background"] = button_color
        e.widget["fg"] = text_color

    # ----------------- Button Handlers -----------------
    def handle_add_student():
        roll_no = entry_roll.get().strip()
        name = entry_name.get().strip()
        student_class = entry_class.get().strip()

        if not roll_no or not name:
            messagebox.showwarning("Input Error", "Roll No and Name are required.")
            return

        add_student(roll_no, name, student_class)
        log(f"Added student: {name} ({roll_no})")

    def handle_capture_faces():
        roll_no = entry_roll.get().strip()
        if not roll_no:
            messagebox.showwarning("Input Error", "Enter Roll No to capture faces.")
            return

        log(f"Starting face capture for roll no: {roll_no}")
        capture_faces_for_student(roll_no)
        log("Face capture completed (or stopped).")

    def handle_train_model():
        log("Training face recognition model...")
        train_and_save_model()
        log("Training completed (if dataset was valid).")

    def handle_take_attendance():
        subject = entry_subject.get().strip()
        if not subject:
            messagebox.showwarning("Input Error", "Enter subject name for attendance.")
            return

        log(f"Starting attendance for subject: {subject}")
        start_attendance(subject)
        log("Attendance session ended.")

    def handle_view_students():
        text = fetch_students_as_text()
        messagebox.showinfo("Students List", text)
        log("Displayed list of students.")

    def handle_qr_attendance():
        if not QR_AVAILABLE:
            messagebox.showerror("QR Error", "QR attendance module not available.")
            return

        subject = entry_subject.get().strip()
        if not subject:
            messagebox.showwarning("Input Error", "Enter subject name for QR attendance.")
            return

        log(f"Starting QR attendance for subject: {subject}")
        start_qr_attendance(subject)
        log("QR attendance session ended.")

    # ----------------- Buttons (styled) -----------------
    def make_button(parent, text, command, col):
        btn = tk.Button(
            parent,
            text=text,
            width=15,
            bg=button_color,
            fg=text_color,
            activebackground=accent_color,
            activeforeground="white",
            font=font_button,
            relief="flat",
            bd=0,
            highlightthickness=0,
            command=command
        )
        btn.grid(row=1, column=col, padx=6, pady=10)
        btn.bind("<Enter>", on_enter)
        btn.bind("<Leave>", on_leave)
        return btn

    make_button(mid_frame, "Add Student", handle_add_student, 0)
    make_button(mid_frame, "Capture Faces", handle_capture_faces, 1)
    make_button(mid_frame, "Train Model", handle_train_model, 2)
    make_button(mid_frame, "Take Attendance", handle_take_attendance, 3)
    make_button(mid_frame, "View Students", handle_view_students, 4)

    if QR_AVAILABLE:
        make_button(mid_frame, "QR Attendance", handle_qr_attendance, 5)

    root.mainloop()


if __name__ == "__main__":
    main()
