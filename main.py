import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from pathlib import Path

# ============================================================
# SCHOOL MANAGEMENT SYSTEM
# Python + Tkinter + SQLite
# Run: python main.py
# ============================================================

DB_FILE = Path(__file__).with_name("school.db")

COLORS = {
    "navy": "#172554",
    "navy2": "#1e3a8a",
    "blue": "#2563eb",
    "blue_light": "#eff6ff",
    "bg": "#f3f6fb",
    "white": "#ffffff",
    "text": "#172033",
    "muted": "#64748b",
    "border": "#e2e8f0",
    "green": "#15803d",
    "red": "#b91c1c",
    "orange": "#c2410c",
}


# ------------------------- DATABASE -------------------------

def connect_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    with connect_db() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admission_no TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            gender TEXT,
            dob TEXT,
            class_name TEXT NOT NULL,
            section TEXT,
            phone TEXT,
            guardian_name TEXT,
            address TEXT,
            admission_date TEXT,
            annual_fee REAL NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Present','Absent','Late')),
            UNIQUE(student_id, attendance_date),
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS examinations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_name TEXT NOT NULL,
            class_name TEXT NOT NULL,
            exam_date TEXT,
            total_marks REAL NOT NULL,
            pass_marks REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            obtained_marks REAL NOT NULL,
            UNIQUE(exam_id, student_id, subject),
            FOREIGN KEY(exam_id) REFERENCES examinations(id) ON DELETE CASCADE,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS fees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            payment_date TEXT NOT NULL,
            payment_mode TEXT,
            remarks TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id) ON DELETE CASCADE
        );
        """)


# ------------------------- HELPERS -------------------------

def money(value):
    return f"₹{float(value or 0):,.2f}"


def valid_number(value, field_name, allow_zero=True):
    try:
        number = float(value)
        if number < 0 or (not allow_zero and number == 0):
            raise ValueError
        return number
    except (ValueError, TypeError):
        raise ValueError(f"{field_name} must be a valid positive number.")


def student_choices():
    with connect_db() as conn:
        rows = conn.execute(
            "SELECT id, admission_no, full_name FROM students ORDER BY full_name"
        ).fetchall()
    return [f"{r['id']} | {r['admission_no']} | {r['full_name']}" for r in rows]


def choice_id(choice):
    try:
        return int(choice.split("|", 1)[0].strip())
    except (AttributeError, ValueError):
        return None


def make_tree(parent, columns, headings, widths=None, height=12):
    wrap = ttk.Frame(parent, style="Card.TFrame")
    wrap.pack(fill="both", expand=True, pady=(10, 0))

    tree = ttk.Treeview(wrap, columns=columns, show="headings", height=height)
    for i, col in enumerate(columns):
        tree.heading(col, text=headings[i])
        tree.column(col, width=(widths[i] if widths else 120), anchor="w")

    yscroll = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
    xscroll = ttk.Scrollbar(wrap, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
    tree.grid(row=0, column=0, sticky="nsew")
    yscroll.grid(row=0, column=1, sticky="ns")
    xscroll.grid(row=1, column=0, sticky="ew")
    wrap.rowconfigure(0, weight=1)
    wrap.columnconfigure(0, weight=1)
    return tree


def clear_tree(tree):
    for item in tree.get_children():
        tree.delete(item)


# ------------------------- MAIN APPLICATION -------------------------

class SchoolManagementApp(tk.Tk):
    def __init__(self):
        super().__init__()
        initialize_database()

        self.title("School Management System")
        self.geometry("1280x800")
        self.minsize(1050, 680)
        self.configure(bg=COLORS["bg"])

        self.current_page = None
        self.nav_buttons = {}

        self.setup_styles()
        self.build_shell()
        self.show_page("Dashboard")

    def setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["white"])
        style.configure("TLabel", background=COLORS["bg"],
                        foreground=COLORS["text"], font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=COLORS["white"],
                        foreground=COLORS["text"], font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"),
                        foreground=COLORS["text"], background=COLORS["bg"])
        style.configure("Sub.TLabel", font=("Segoe UI", 10),
                        foreground=COLORS["muted"], background=COLORS["bg"])
        style.configure("CardTitle.TLabel", font=("Segoe UI", 10),
                        foreground=COLORS["muted"], background=COLORS["white"])
        style.configure("CardValue.TLabel", font=("Segoe UI", 21, "bold"),
                        foreground=COLORS["navy"], background=COLORS["white"])
        style.configure("TEntry", padding=8, font=("Segoe UI", 10))
        style.configure("TCombobox", padding=7, font=("Segoe UI", 10))
        style.configure("Treeview", rowheight=29, font=("Segoe UI", 9),
                        background=COLORS["white"], fieldbackground=COLORS["white"])
        style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"),
                        background="#eaf0f8", foreground=COLORS["navy"], padding=8)
        style.map("Treeview", background=[("selected", "#dbeafe")],
                  foreground=[("selected", COLORS["navy"])])
        style.configure("Primary.TButton", background=COLORS["blue"],
                        foreground="white", padding=(14, 9),
                        font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.map("Primary.TButton", background=[("active", COLORS["navy2"])])
        style.configure("Secondary.TButton", background="#e8eef8",
                        foreground=COLORS["navy"], padding=(12, 8),
                        font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#dbeafe")])
        style.configure("Danger.TButton", background="#fee2e2",
                        foreground=COLORS["red"], padding=(12, 8),
                        font=("Segoe UI", 9, "bold"), borderwidth=0)
        style.configure("TNotebook", background=COLORS["bg"], borderwidth=0)

    def build_shell(self):
        self.sidebar = tk.Frame(self, bg=COLORS["navy"], width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=COLORS["navy"])
        brand.pack(fill="x", padx=20, pady=(25, 30))
        tk.Label(brand, text="SMS", bg=COLORS["blue"], fg="white",
                 font=("Segoe UI", 15, "bold"), width=4, height=2).pack(anchor="w")
        tk.Label(brand, text="School Manager", bg=COLORS["navy"], fg="white",
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(12, 2))
        tk.Label(brand, text="ADMINISTRATION PANEL", bg=COLORS["navy"],
                 fg="#a5b4fc", font=("Segoe UI", 8, "bold")).pack(anchor="w")

        nav_items = [
            ("Dashboard", "▦"),
            ("Student Admission", "＋"),
            ("Attendance", "✓"),
            ("Examination", "▤"),
            ("Results", "★"),
            ("Fee Management", "₹"),
        ]
        for name, symbol in nav_items:
            btn = tk.Button(
                self.sidebar, text=f"   {symbol}    {name}",
                command=lambda n=name: self.show_page(n),
                anchor="w", relief="flat", bd=0,
                bg=COLORS["navy"], fg="#dbeafe",
                activebackground=COLORS["navy2"], activeforeground="white",
                font=("Segoe UI", 10), padx=15, pady=13, cursor="hand2"
            )
            btn.pack(fill="x", padx=12, pady=2)
            self.nav_buttons[name] = btn

        tk.Label(self.sidebar, text="School Management System\nLocal desktop application",
                 bg=COLORS["navy"], fg="#94a3b8",
                 font=("Segoe UI", 8), justify="left").pack(side="bottom",
                                                           anchor="w", padx=20, pady=20)

        self.main_area = tk.Frame(self, bg=COLORS["bg"])
        self.main_area.pack(side="left", fill="both", expand=True)

        topbar = tk.Frame(self.main_area, bg="white", height=62)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        tk.Label(topbar, text="SCHOOL MANAGEMENT SYSTEM",
                 bg="white", fg=COLORS["navy"],
                 font=("Segoe UI", 10, "bold")).pack(side="left", padx=28)
        self.date_label = tk.Label(topbar, text=date.today().strftime("%d %B %Y"),
                                   bg="white", fg=COLORS["muted"],
                                   font=("Segoe UI", 9))
        self.date_label.pack(side="right", padx=28)

        self.page_host = tk.Frame(self.main_area, bg=COLORS["bg"])
        self.page_host.pack(fill="both", expand=True, padx=28, pady=24)

    def show_page(self, name):
        for nav_name, button in self.nav_buttons.items():
            button.configure(
                bg=COLORS["navy2"] if nav_name == name else COLORS["navy"],
                fg="white" if nav_name == name else "#dbeafe"
            )

        for widget in self.page_host.winfo_children():
            widget.destroy()

        self.current_page = name
        pages = {
            "Dashboard": self.page_dashboard,
            "Student Admission": self.page_students,
            "Attendance": self.page_attendance,
            "Examination": self.page_examination,
            "Results": self.page_results,
            "Fee Management": self.page_fees,
        }
        pages[name]()

    def page_heading(self, title, subtitle):
        tk.Label(self.page_host, text=title, bg=COLORS["bg"],
                 fg=COLORS["text"], font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(self.page_host, text=subtitle, bg=COLORS["bg"],
                 fg=COLORS["muted"], font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 18))

    def card(self, parent, title, value, accent):
        frame = tk.Frame(parent, bg="white", highlightbackground=COLORS["border"],
                         highlightthickness=1, padx=18, pady=16)
        tk.Label(frame, text=title.upper(), bg="white", fg=COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(frame, text=value, bg="white", fg=accent,
                 font=("Segoe UI", 21, "bold")).pack(anchor="w", pady=(8, 0))
        return frame

    # ------------------------- DASHBOARD -------------------------

    def page_dashboard(self):
        self.page_heading("Dashboard", "Overview of your school's key information.")

        with connect_db() as conn:
            total_students = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
            today_present = conn.execute(
                "SELECT COUNT(*) FROM attendance WHERE attendance_date=? AND status='Present'",
                (date.today().isoformat(),)
            ).fetchone()[0]
            today_absent = conn.execute(
                "SELECT COUNT(*) FROM attendance WHERE attendance_date=? AND status='Absent'",
                (date.today().isoformat(),)
            ).fetchone()[0]
            paid_total = conn.execute("SELECT COALESCE(SUM(amount),0) FROM fees").fetchone()[0]
            fee_due = conn.execute("""
                SELECT COALESCE(SUM(
                    CASE WHEN s.annual_fee - COALESCE(p.paid,0) > 0
                    THEN s.annual_fee - COALESCE(p.paid,0) ELSE 0 END
                ),0)
                FROM students s
                LEFT JOIN (SELECT student_id, SUM(amount) AS paid
                           FROM fees GROUP BY student_id) p
                ON s.id=p.student_id
            """).fetchone()[0]

        cards = tk.Frame(self.page_host, bg=COLORS["bg"])
        cards.pack(fill="x")
        values = [
            ("Total Students", str(total_students), COLORS["blue"]),
            ("Present Today", str(today_present), COLORS["green"]),
            ("Absent Today", str(today_absent), COLORS["red"]),
            ("Fees Collected", money(paid_total), COLORS["orange"]),
        ]
        for i, (title, value, color) in enumerate(values):
            card = self.card(cards, title, value, color)
            card.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            cards.columnconfigure(i, weight=1)

        lower = tk.Frame(self.page_host, bg=COLORS["bg"])
        lower.pack(fill="both", expand=True, pady=18)

        info = tk.Frame(lower, bg="white", highlightbackground=COLORS["border"],
                        highlightthickness=1, padx=22, pady=20)
        info.pack(side="left", fill="both", expand=True, padx=(0, 10))
        tk.Label(info, text="Quick Actions", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 15))
        actions = [
            ("＋  Add New Student", "Student Admission"),
            ("✓  Mark Attendance", "Attendance"),
            ("▤  Add Examination", "Examination"),
            ("₹  Record Fee Payment", "Fee Management"),
        ]
        for text, page in actions:
            ttk.Button(info, text=text, style="Secondary.TButton",
                       command=lambda p=page: self.show_page(p)).pack(fill="x", pady=5)

        summary = tk.Frame(lower, bg="white", highlightbackground=COLORS["border"],
                           highlightthickness=1, padx=22, pady=20)
        summary.pack(side="left", fill="both", expand=True, padx=(10, 0))
        tk.Label(summary, text="Fee Summary", bg="white", fg=COLORS["text"],
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 15))
        tk.Label(summary, text="Total pending fees", bg="white", fg=COLORS["muted"],
                 font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(summary, text=money(fee_due), bg="white", fg=COLORS["red"],
                 font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=(5, 18))
        tk.Label(summary, text="Attendance figures show records entered for today.",
                 bg="white", fg=COLORS["muted"], font=("Segoe UI", 9),
                 wraplength=330, justify="left").pack(anchor="w")

    # ------------------------- STUDENT ADMISSION -------------------------

    def page_students(self):
        self.page_heading("Student Admission", "Add, edit, search and manage student records.")

        form = tk.Frame(self.page_host, bg="white", highlightbackground=COLORS["border"],
                        highlightthickness=1, padx=18, pady=15)
        form.pack(fill="x")

        fields = [
            ("Admission No*", "admission_no"),
            ("Full Name*", "full_name"),
            ("Gender", "gender"),
            ("Date of Birth (YYYY-MM-DD)", "dob"),
            ("Class*", "class_name"),
            ("Section", "section"),
            ("Phone", "phone"),
            ("Guardian Name", "guardian_name"),
            ("Address", "address"),
            ("Admission Date (YYYY-MM-DD)", "admission_date"),
            ("Annual Fee", "annual_fee"),
        ]
        self.student_vars = {}
        for i, (label, key) in enumerate(fields):
            row, col = divmod(i, 3)
            cell = tk.Frame(form, bg="white")
            cell.grid(row=row, column=col, sticky="ew", padx=8, pady=5)
            tk.Label(cell, text=label, bg="white", fg=COLORS["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            var = tk.StringVar()
            self.student_vars[key] = var
            if key == "gender":
                widget = ttk.Combobox(cell, textvariable=var,
                                      values=["Male", "Female", "Other"], state="readonly")
            else:
                widget = ttk.Entry(cell, textvariable=var)
            widget.pack(fill="x", pady=(4, 0))
        for c in range(3):
            form.columnconfigure(c, weight=1)

        buttons = tk.Frame(form, bg="white")
        buttons.grid(row=4, column=0, columnspan=3, sticky="w", padx=8, pady=(10, 0))
        ttk.Button(buttons, text="Add Student", style="Primary.TButton",
                   command=self.add_student).pack(side="left", padx=(0, 7))
        ttk.Button(buttons, text="Update Selected", style="Secondary.TButton",
                   command=self.update_student).pack(side="left", padx=7)
        ttk.Button(buttons, text="Delete Selected", style="Danger.TButton",
                   command=self.delete_student).pack(side="left", padx=7)
        ttk.Button(buttons, text="Clear Form", style="Secondary.TButton",
                   command=self.clear_student_form).pack(side="left", padx=7)

        searchrow = tk.Frame(self.page_host, bg=COLORS["bg"])
        searchrow.pack(fill="x", pady=(15, 0))
        tk.Label(searchrow, text="Search student:", bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(side="left")
        self.student_search = tk.StringVar()
        ttk.Entry(searchrow, textvariable=self.student_search, width=32).pack(side="left", padx=8)
        ttk.Button(searchrow, text="Search", style="Secondary.TButton",
                   command=self.load_students).pack(side="left")
        ttk.Button(searchrow, text="Show All", style="Secondary.TButton",
                   command=lambda: (self.student_search.set(""), self.load_students())).pack(side="left", padx=6)

        cols = ("id", "admission_no", "full_name", "class_name", "section", "phone", "annual_fee")
        self.student_tree = make_tree(self.page_host, cols,
            ("ID", "Admission No", "Student Name", "Class", "Section", "Phone", "Annual Fee"),
            (45, 115, 180, 80, 70, 110, 100), height=9)
        self.student_tree.bind("<<TreeviewSelect>>", self.select_student)
        self.load_students()

    def student_form_data(self):
        data = {key: var.get().strip() for key, var in self.student_vars.items()}
        if not data["admission_no"] or not data["full_name"] or not data["class_name"]:
            raise ValueError("Admission number, full name and class are required.")
        data["annual_fee"] = valid_number(data["annual_fee"] or "0", "Annual fee")
        return data

    def add_student(self):
        try:
            d = self.student_form_data()
            with connect_db() as conn:
                conn.execute("""
                    INSERT INTO students
                    (admission_no,full_name,gender,dob,class_name,section,phone,
                     guardian_name,address,admission_date,annual_fee)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """, tuple(d[k] for k in (
                    "admission_no","full_name","gender","dob","class_name","section",
                    "phone","guardian_name","address","admission_date","annual_fee")))
            messagebox.showinfo("Success", "Student admitted successfully.")
            self.clear_student_form()
            self.load_students()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "This admission number already exists.")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    def update_student(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Select Student", "Select a student from the table first.")
            return
        student_id = self.student_tree.item(selected[0])["values"][0]
        try:
            d = self.student_form_data()
            with connect_db() as conn:
                conn.execute("""
                    UPDATE students SET admission_no=?,full_name=?,gender=?,dob=?,
                    class_name=?,section=?,phone=?,guardian_name=?,address=?,
                    admission_date=?,annual_fee=? WHERE id=?
                """, tuple(d[k] for k in (
                    "admission_no","full_name","gender","dob","class_name","section",
                    "phone","guardian_name","address","admission_date","annual_fee")) + (student_id,))
            messagebox.showinfo("Updated", "Student record updated.")
            self.clear_student_form()
            self.load_students()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Admission number is already in use.")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    def delete_student(self):
        selected = self.student_tree.selection()
        if not selected:
            messagebox.showwarning("Select Student", "Select a student first.")
            return
        student_id = self.student_tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Confirm Delete", "Delete this student and related records?"):
            with connect_db() as conn:
                conn.execute("DELETE FROM students WHERE id=?", (student_id,))
            self.clear_student_form()
            self.load_students()

    def select_student(self, _event=None):
        selected = self.student_tree.selection()
        if not selected:
            return
        student_id = self.student_tree.item(selected[0])["values"][0]
        with connect_db() as conn:
            row = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
        if row:
            for key, var in self.student_vars.items():
                var.set(row[key] if row[key] is not None else "")

    def clear_student_form(self):
        for var in self.student_vars.values():
            var.set("")
        if hasattr(self, "student_tree"):
            self.student_tree.selection_remove(self.student_tree.selection())

    def load_students(self):
        if not hasattr(self, "student_tree"):
            return
        clear_tree(self.student_tree)
        term = self.student_search.get().strip()
        with connect_db() as conn:
            rows = conn.execute("""
                SELECT id,admission_no,full_name,class_name,section,phone,annual_fee
                FROM students
                WHERE admission_no LIKE ? OR full_name LIKE ? OR class_name LIKE ?
                ORDER BY id DESC
            """, (f"%{term}%", f"%{term}%", f"%{term}%")).fetchall()
        for r in rows:
            self.student_tree.insert("", "end", values=(
                r["id"], r["admission_no"], r["full_name"], r["class_name"],
                r["section"], r["phone"], money(r["annual_fee"])
            ))

    # ------------------------- ATTENDANCE -------------------------

    def page_attendance(self):
        self.page_heading("Attendance Management", "Record daily attendance and review attendance history.")

        form = tk.Frame(self.page_host, bg="white", highlightbackground=COLORS["border"],
                        highlightthickness=1, padx=18, pady=16)
        form.pack(fill="x")

        self.att_student = tk.StringVar()
        self.att_date = tk.StringVar(value=date.today().isoformat())
        self.att_status = tk.StringVar(value="Present")

        tk.Label(form, text="Student", bg="white", fg=COLORS["muted"]).grid(row=0, column=0, sticky="w")
        self.att_student_combo = ttk.Combobox(form, textvariable=self.att_student,
                                              values=student_choices(), width=40, state="readonly")
        self.att_student_combo.grid(row=1, column=0, padx=(0, 12), pady=6, sticky="ew")
        tk.Label(form, text="Date (YYYY-MM-DD)", bg="white", fg=COLORS["muted"]).grid(row=0, column=1, sticky="w")
        ttk.Entry(form, textvariable=self.att_date, width=20).grid(row=1, column=1, padx=12, pady=6)
        tk.Label(form, text="Status", bg="white", fg=COLORS["muted"]).grid(row=0, column=2, sticky="w")
        ttk.Combobox(form, textvariable=self.att_status,
                     values=["Present", "Absent", "Late"], state="readonly",
                     width=15).grid(row=1, column=2, padx=12, pady=6)
        ttk.Button(form, text="Save Attendance", style="Primary.TButton",
                   command=self.save_attendance).grid(row=1, column=3, padx=12)
        form.columnconfigure(0, weight=1)

        ttk.Button(self.page_host, text="Refresh Student List", style="Secondary.TButton",
                   command=self.refresh_attendance_students).pack(anchor="w", pady=(12, 0))

        cols = ("id", "date", "admission", "name", "class", "status")
        self.att_tree = make_tree(self.page_host, cols,
            ("ID", "Date", "Admission No", "Student", "Class", "Status"),
            (45, 110, 120, 190, 80, 90), height=13)
        self.load_attendance()

    def refresh_attendance_students(self):
        self.att_student_combo["values"] = student_choices()

    def save_attendance(self):
        student_id = choice_id(self.att_student.get())
        if not student_id:
            messagebox.showwarning("Required", "Please select a student.")
            return
        try:
            date.fromisoformat(self.att_date.get().strip())
        except ValueError:
            messagebox.showerror("Invalid Date", "Use YYYY-MM-DD format.")
            return
        try:
            with connect_db() as conn:
                conn.execute("""
                    INSERT INTO attendance(student_id,attendance_date,status)
                    VALUES(?,?,?)
                    ON CONFLICT(student_id,attendance_date)
                    DO UPDATE SET status=excluded.status
                """, (student_id, self.att_date.get().strip(), self.att_status.get()))
            self.load_attendance()
            messagebox.showinfo("Saved", "Attendance saved successfully.")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def load_attendance(self):
        if not hasattr(self, "att_tree"):
            return
        clear_tree(self.att_tree)
        with connect_db() as conn:
            rows = conn.execute("""
                SELECT a.id,a.attendance_date,s.admission_no,s.full_name,
                       s.class_name,a.status
                FROM attendance a JOIN students s ON s.id=a.student_id
                ORDER BY a.attendance_date DESC,a.id DESC
            """).fetchall()
        for r in rows:
            self.att_tree.insert("", "end", values=(
                r["id"], r["attendance_date"], r["admission_no"],
                r["full_name"], r["class_name"], r["status"]
            ))

    # ------------------------- EXAMINATIONS -------------------------

    def page_examination(self):
        self.page_heading("Examination Management", "Create examinations and enter marks for students.")

        exam_form = tk.Frame(self.page_host, bg="white", highlightbackground=COLORS["border"],
                             highlightthickness=1, padx=18, pady=15)
        exam_form.pack(fill="x")
        tk.Label(exam_form, text="Create Examination", bg="white",
                 fg=COLORS["text"], font=("Segoe UI", 12, "bold")).grid(
                     row=0, column=0, columnspan=4, sticky="w", pady=(0, 10))

        self.exam_name = tk.StringVar()
        self.exam_class = tk.StringVar()
        self.exam_date = tk.StringVar(value=date.today().isoformat())
        self.exam_total = tk.StringVar(value="100")
        self.exam_pass = tk.StringVar(value="33")

        labels = ["Exam Name", "Class", "Exam Date", "Total Marks", "Pass Marks"]
        vars_ = [self.exam_name, self.exam_class, self.exam_date, self.exam_total, self.exam_pass]
        for i, (label, var) in enumerate(zip(labels, vars_)):
            cell = tk.Frame(exam_form, bg="white")
            cell.grid(row=1, column=i, padx=6, sticky="ew")
            tk.Label(cell, text=label, bg="white", fg=COLORS["muted"]).pack(anchor="w")
            ttk.Entry(cell, textvariable=var, width=17).pack(fill="x", pady=5)
            exam_form.columnconfigure(i, weight=1)
        ttk.Button(exam_form, text="Create Exam", style="Primary.TButton",
                   command=self.create_exam).grid(row=2, column=0, sticky="w", padx=6, pady=8)

        marks_form = tk.Frame(self.page_host, bg="white", highlightbackground=COLORS["border"],
                              highlightthickness=1, padx=18, pady=14)
        marks_form.pack(fill="x", pady=(12, 0))
        tk.Label(marks_form, text="Enter Student Marks", bg="white",
                 fg=COLORS["text"], font=("Segoe UI", 12, "bold")).grid(
                     row=0, column=0, columnspan=5, sticky="w", pady=(0, 8))

        self.mark_exam = tk.StringVar()
        self.mark_student = tk.StringVar()
        self.mark_subject = tk.StringVar()
        self.mark_value = tk.StringVar()

        self.exam_combo = ttk.Combobox(marks_form, textvariable=self.mark_exam,
                                       state="readonly", width=28)
        self.exam_combo.grid(row=1, column=0, padx=5, pady=5)
        self.mark_student_combo = ttk.Combobox(marks_form, textvariable=self.mark_student,
                                               values=student_choices(), state="readonly", width=32)
        self.mark_student_combo.grid(row=1, column=1, padx=5, pady=5)
        ttk.Entry(marks_form, textvariable=self.mark_subject, width=20).grid(row=1, column=2, padx=5, pady=5)
        ttk.Entry(marks_form, textvariable=self.mark_value, width=14).grid(row=1, column=3, padx=5, pady=5)
        ttk.Button(marks_form, text="Save Marks", style="Primary.TButton",
                   command=self.save_marks).grid(row=1, column=4, padx=5, pady=5)

        for widget, hint in [
            (self.exam_combo, "Select examination"),
            (self.mark_student_combo, "Select student"),
        ]:
            widget.set(hint)

        ttk.Button(self.page_host, text="Refresh Lists", style="Secondary.TButton",
                   command=self.refresh_exam_lists).pack(anchor="w", pady=(10, 0))

        self.exam_tree = make_tree(self.page_host,
            ("id", "name", "class", "date", "total", "pass"),
            ("ID", "Exam Name", "Class", "Date", "Total Marks", "Pass Marks"),
            (45, 200, 90, 110, 100, 100), height=7)
        self.load_exams()

    def refresh_exam_lists(self):
        self.exam_combo["values"] = self.get_exam_choices()
        self.mark_student_combo["values"] = student_choices()
        self.mark_student_combo.set("")

    def get_exam_choices(self):
        with connect_db() as conn:
            rows = conn.execute("SELECT id,exam_name,class_name FROM examinations ORDER BY id DESC").fetchall()
        return [f"{r['id']} | {r['exam_name']} | {r['class_name']}" for r in rows]

    def create_exam(self):
        name = self.exam_name.get().strip()
        class_name = self.exam_class.get().strip()
        if not name or not class_name:
            messagebox.showwarning("Required", "Exam name and class are required.")
            return
        try:
            date.fromisoformat(self.exam_date.get().strip())
            total = valid_number(self.exam_total.get(), "Total marks", allow_zero=False)
            passing = valid_number(self.exam_pass.get(), "Pass marks")
            if passing > total:
                raise ValueError("Pass marks cannot be greater than total marks.")
            with connect_db() as conn:
                conn.execute("""
                    INSERT INTO examinations(exam_name,class_name,exam_date,total_marks,pass_marks)
                    VALUES(?,?,?,?,?)
                """, (name, class_name, self.exam_date.get().strip(), total, passing))
            self.load_exams()
            self.refresh_exam_lists()
            messagebox.showinfo("Success", "Examination created.")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    def save_marks(self):
        exam_id = choice_id(self.mark_exam.get())
        student_id = choice_id(self.mark_student.get())
        subject = self.mark_subject.get().strip()
        if not exam_id or not student_id or not subject:
            messagebox.showwarning("Required", "Select exam and student, and enter subject.")
            return
        try:
            marks = valid_number(self.mark_value.get(), "Obtained marks")
            with connect_db() as conn:
                exam = conn.execute("SELECT * FROM examinations WHERE id=?", (exam_id,)).fetchone()
                student = conn.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
                if not exam or not student:
                    raise ValueError("Selected exam or student was not found.")
                if student["class_name"].strip().lower() != exam["class_name"].strip().lower():
                    raise ValueError("Student class does not match the examination class.")
                if marks > exam["total_marks"]:
                    raise ValueError("Obtained marks cannot exceed total marks.")
                conn.execute("""
                    INSERT INTO results(exam_id,student_id,subject,obtained_marks)
                    VALUES(?,?,?,?)
                    ON CONFLICT(exam_id,student_id,subject)
                    DO UPDATE SET obtained_marks=excluded.obtained_marks
                """, (exam_id, student_id, subject, marks))
            self.mark_subject.set("")
            self.mark_value.set("")
            messagebox.showinfo("Saved", "Student marks saved.")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    def load_exams(self):
        if not hasattr(self, "exam_tree"):
            return
        clear_tree(self.exam_tree)
        with connect_db() as conn:
            rows = conn.execute("SELECT * FROM examinations ORDER BY id DESC").fetchall()
        for r in rows:
            self.exam_tree.insert("", "end", values=(
                r["id"], r["exam_name"], r["class_name"], r["exam_date"],
                r["total_marks"], r["pass_marks"]
            ))
        if hasattr(self, "exam_combo"):
            self.exam_combo["values"] = self.get_exam_choices()

    # ------------------------- RESULTS -------------------------

    def page_results(self):
        self.page_heading("Results", "View student marks, percentages, grades and pass/fail status.")

        bar = tk.Frame(self.page_host, bg=COLORS["bg"])
        bar.pack(fill="x")
        self.result_exam = tk.StringVar()
        self.result_exam_combo = ttk.Combobox(
            bar, textvariable=self.result_exam, values=self.get_exam_choices(),
            state="readonly", width=45
        )
        self.result_exam_combo.pack(side="left", padx=(0, 8))
        ttk.Button(bar, text="Load Results", style="Primary.TButton",
                   command=self.load_results).pack(side="left")
        ttk.Button(bar, text="Refresh Exams", style="Secondary.TButton",
                   command=self.refresh_result_exams).pack(side="left", padx=8)

        cols = ("student", "admission", "class", "subject", "marks", "total", "percent", "grade", "status")
        self.result_tree = make_tree(self.page_host, cols,
            ("Student", "Admission No", "Class", "Subject", "Obtained", "Out Of",
             "Percentage", "Grade", "Status"),
            (150, 110, 65, 110, 75, 65, 85, 65, 80), height=16)

    def refresh_result_exams(self):
        self.result_exam_combo["values"] = self.get_exam_choices()

    def load_results(self):
        exam_id = choice_id(self.result_exam.get())
        if not exam_id:
            messagebox.showwarning("Select Exam", "Please select an examination.")
            return
        clear_tree(self.result_tree)
        with connect_db() as conn:
            rows = conn.execute("""
                SELECT r.obtained_marks,r.subject,s.full_name,s.admission_no,
                       s.class_name,e.total_marks,e.pass_marks
                FROM results r
                JOIN students s ON s.id=r.student_id
                JOIN examinations e ON e.id=r.exam_id
                WHERE r.exam_id=?
                ORDER BY s.full_name,r.subject
            """, (exam_id,)).fetchall()

        for r in rows:
            percent = (r["obtained_marks"] / r["total_marks"] * 100) if r["total_marks"] else 0
            if percent >= 90:
                grade = "A+"
            elif percent >= 80:
                grade = "A"
            elif percent >= 70:
                grade = "B"
            elif percent >= 60:
                grade = "C"
            elif percent >= 50:
                grade = "D"
            else:
                grade = "F"
            status = "Pass" if r["obtained_marks"] >= r["pass_marks"] else "Fail"
            self.result_tree.insert("", "end", values=(
                r["full_name"], r["admission_no"], r["class_name"], r["subject"],
                r["obtained_marks"], r["total_marks"], f"{percent:.1f}%",
                grade, status
            ))
        if not rows:
            messagebox.showinfo("No Results", "No marks have been entered for this examination yet.")

    # ------------------------- FEE MANAGEMENT -------------------------

    def page_fees(self):
        self.page_heading("Fee Management", "Record fee payments and track each student's pending balance.")

        form = tk.Frame(self.page_host, bg="white", highlightbackground=COLORS["border"],
                        highlightthickness=1, padx=18, pady=15)
        form.pack(fill="x")

        self.fee_student = tk.StringVar()
        self.fee_amount = tk.StringVar()
        self.fee_date = tk.StringVar(value=date.today().isoformat())
        self.fee_mode = tk.StringVar(value="Cash")
        self.fee_remarks = tk.StringVar()

        tk.Label(form, text="Student", bg="white", fg=COLORS["muted"]).grid(row=0, column=0, sticky="w")
        self.fee_student_combo = ttk.Combobox(form, textvariable=self.fee_student,
                                              values=student_choices(), state="readonly", width=36)
        self.fee_student_combo.grid(row=1, column=0, padx=(0, 10), pady=6, sticky="ew")
        tk.Label(form, text="Amount", bg="white", fg=COLORS["muted"]).grid(row=0, column=1, sticky="w")
        ttk.Entry(form, textvariable=self.fee_amount, width=16).grid(row=1, column=1, padx=10, pady=6)
        tk.Label(form, text="Payment Date (YYYY-MM-DD)", bg="white", fg=COLORS["muted"]).grid(row=0, column=2, sticky="w")
        ttk.Entry(form, textvariable=self.fee_date, width=20).grid(row=1, column=2, padx=10, pady=6)
        tk.Label(form, text="Payment Mode", bg="white", fg=COLORS["muted"]).grid(row=0, column=3, sticky="w")
        ttk.Combobox(form, textvariable=self.fee_mode,
                     values=["Cash", "UPI", "Card", "Bank Transfer", "Cheque"],
                     state="readonly", width=17).grid(row=1, column=3, padx=10, pady=6)
        tk.Label(form, text="Remarks", bg="white", fg=COLORS["muted"]).grid(row=2, column=0, sticky="w")
        ttk.Entry(form, textvariable=self.fee_remarks, width=36).grid(row=3, column=0, padx=(0, 10), pady=6, sticky="ew")
        ttk.Button(form, text="Record Payment", style="Primary.TButton",
                   command=self.record_fee).grid(row=3, column=1, padx=10, pady=6, sticky="w")
        ttk.Button(form, text="Refresh Students", style="Secondary.TButton",
                   command=self.refresh_fee_students).grid(row=3, column=2, padx=10, pady=6, sticky="w")
        form.columnconfigure(0, weight=1)

        cols = ("id", "admission", "student", "annual", "paid", "balance", "last_date")
        self.fee_tree = make_tree(self.page_host, cols,
            ("ID", "Admission No", "Student", "Annual Fee", "Paid", "Balance", "Last Payment"),
            (45, 110, 170, 100, 100, 100, 110), height=12)
        self.load_fee_summary()

    def refresh_fee_students(self):
        self.fee_student_combo["values"] = student_choices()

    def record_fee(self):
        student_id = choice_id(self.fee_student.get())
        if not student_id:
            messagebox.showwarning("Required", "Please select a student.")
            return
        try:
            amount = valid_number(self.fee_amount.get(), "Payment amount", allow_zero=False)
            date.fromisoformat(self.fee_date.get().strip())
            with connect_db() as conn:
                student = conn.execute("SELECT annual_fee FROM students WHERE id=?", (student_id,)).fetchone()
                paid = conn.execute(
                    "SELECT COALESCE(SUM(amount),0) FROM fees WHERE student_id=?", (student_id,)
                ).fetchone()[0]
                if amount > max(0, student["annual_fee"] - paid):
                    if not messagebox.askyesno(
                        "Payment exceeds balance",
                        "This payment is greater than the student's remaining annual fee. Record it anyway?"
                    ):
                        return
                conn.execute("""
                    INSERT INTO fees(student_id,amount,payment_date,payment_mode,remarks)
                    VALUES(?,?,?,?,?)
                """, (student_id, amount, self.fee_date.get().strip(),
                      self.fee_mode.get(), self.fee_remarks.get().strip()))
            self.fee_amount.set("")
            self.fee_remarks.set("")
            self.load_fee_summary()
            messagebox.showinfo("Success", "Fee payment recorded.")
        except ValueError as e:
            messagebox.showerror("Invalid Input", str(e))

    def load_fee_summary(self):
        if not hasattr(self, "fee_tree"):
            return
        clear_tree(self.fee_tree)
        with connect_db() as conn:
            rows = conn.execute("""
                SELECT s.id,s.admission_no,s.full_name,s.annual_fee,
                       COALESCE(SUM(f.amount),0) AS paid,
                       MAX(f.payment_date) AS last_date
                FROM students s LEFT JOIN fees f ON f.student_id=s.id
                GROUP BY s.id
                ORDER BY s.full_name
            """).fetchall()
        for r in rows:
            balance = max(0, r["annual_fee"] - r["paid"])
            self.fee_tree.insert("", "end", values=(
                r["id"], r["admission_no"], r["full_name"], money(r["annual_fee"]),
                money(r["paid"]), money(balance), r["last_date"] or "-"
            ))


if __name__ == "__main__":
    app = SchoolManagementApp()
    app.mainloop()
