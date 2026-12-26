import csv
from datetime import datetime
import sqlite3
from tkinter import filedialog, messagebox
import customtkinter as ctk
import matplotlib
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

matplotlib.use("TkAgg")

DB_NAME = "exam_system.db"

THEMES = {
    "dark": {
        "bg": "#111827",           # رمادي داكن جداً للخلفية الرئيسية
        "sidebar": "#1F2937",      # رمادي داكن للقائمة الجانبية
        "card": "#1F2937",         # خلفية البطاقات
        "row": "#374151",          # خلفية الصفوف الداخلية
        "text": "#FFFFFF",         # أبيض نقي للنصوص
        "muted": "#D1D5DB",        # رمادي فاتح للنصوص الثانوية
        "accent": "#F472B6",       # وردي للعناوين والتمييز
        "accent_hover": "#EC4899", # وردي أغمق عند التمرير
        "primary_btn": "#881337",  # عنابي للأزرار الرئيسية
        "primary_hover": "#9F1239",
        "nav_active": "#881337",   # عنابي للزر النشط
        "danger": "#BE123C",
        "danger_hover": "#9F1239",
        "chart_bg": "#1F2937",
        "chart_plot": "#374151",
        "chart_text": "#FFFFFF",
    },
    "light": {
        "bg": "#FFFFFF",           # أبيض للوضع النهاري
        "sidebar": "#F9FAFB",      # أبيض مائل للرمادي للقائمة الجانبية
        "card": "#F9FAFB",         # بطاقات بيضاء/فاتحة
        "row": "#FCE7F3",          # وردي فاتح جداً للصفوف
        "text": "#1F2937",         # رمادي داكن واضح للنصوص
        "muted": "#4B5563",        # نص ثانوي
        "accent": "#881337",       # عنابي للعناوين والتمييز
        "accent_hover": "#9F1239",
        "primary_btn": "#881337",  # عنابي للأزرار الرئيسية
        "primary_hover": "#9F1239",
        "nav_active": "#FCE7F3",
        "danger": "#BE123C",
        "danger_hover": "#9F1239",
        "chart_bg": "#FFFFFF",
        "chart_plot": "#F9FAFB",
        "chart_text": "#1F2937",
    },
}

# Application Settings
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def get_connection():
    return sqlite3.connect(DB_NAME)


def connect_database():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_number TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            department TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            question_text TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_option TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS exam_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            exam_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            percentage REAL NOT NULL,
            grade TEXT NOT NULL,
            submitted_at TEXT NOT NULL,
            FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    """)

    # Seed sample students if empty
    cur.execute("SELECT COUNT(*) FROM students")
    if cur.fetchone()[0] == 0:
        sample_students = [
            ("STU-101", "أحمد علي", "Python"),
            ("STU-102", "سارة محمود", "PHP"),
            ("STU-103", "عمر حسن", "HTML"),
        ]
        cur.executemany(
            "INSERT INTO students (student_number, name, department) VALUES (?, ?, ?)",
            sample_students,
        )

    # Seed sample questions per subject if empty
    cur.execute("SELECT COUNT(*) FROM questions")
    if cur.fetchone()[0] == 0:
        sample_questions = [
            # Python
            (
                "Python",
                "ما هي الدالة المستخدمة لطباعة مخرجات في بايثون؟",
                "echo()",
                "print()",
                "console.log()",
                "printf()",
                "B",
            ),
            (
                "Python",
                "أي من التالي يمثل قائمة (List) في بايثون؟",
                "{1, 2, 3}",
                "(1, 2, 3)",
                "[1, 2, 3]",
                "<1, 2, 3>",
                "C",
            ),
            (
                "Python",
                "ما نوع البيانات الناتج عن {'a': 1}؟",
                "tuple",
                "list",
                "set",
                "dict",
                "D",
            ),
            # PHP
            (
                "PHP",
                "بأي رمز تبدأ المتغيرات في لغة PHP؟",
                "$",
                "#",
                "@",
                "&",
                "A",
            ),
            (
                "PHP",
                "أي دالة تُستخدم لتضمين ملف في PHP وتُوقف التنفيذ عند الفشل؟",
                "include",
                "require",
                "import",
                "fetch",
                "B",
            ),
            (
                "PHP",
                "ما هي المصفوفة الفائقة لتخزين بيانات POST؟",
                "$_GET",
                "$_SERVER",
                "$_POST",
                "$_SESSION",
                "C",
            ),
            # HTML
            (
                "HTML",
                "ما الوسم المسؤول عن إنشاء رابط تشعبي في HTML؟",
                "<link>",
                "<a>",
                "<href>",
                "<url>",
                "B",
            ),
            (
                "HTML",
                "أي وسم يُستخدم لإدراج صورة في الصفحة؟",
                "<img>",
                "<picture>",
                "<src>",
                "<media>",
                "A",
            ),
            (
                "HTML",
                "ما الوسم الصحيح لأكبر عنوان رئيسي؟",
                "<h6>",
                "<head>",
                "<h1>",
                "<title>",
                "C",
            ),
        ]
        cur.executemany(
            """
            INSERT INTO questions
            (subject, question_text, option_a, option_b, option_c, option_d, correct_option)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            sample_questions,
        )

    conn.commit()
    conn.close()


def calculate_grade(percentage: float) -> str:
    if percentage >= 90:
        return "A"
    if percentage >= 80:
        return "B"
    if percentage >= 70:
        return "C"
    if percentage >= 60:
        return "D"
    return "F"


def normalize_subject(value: str) -> str:
    return value.strip()


class ExamSystem(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.theme_mode = "dark"
        self.colors = THEMES[self.theme_mode]

        self.title("AI Exam Management System")
        self.geometry("1220x760")
        self.minsize(1000, 640)
        self.configure(fg_color=self.colors["bg"])

        connect_database()

        self.sidebar_buttons = {}
        self.current_page = "dashboard"
        self._current_fig = None

        self.build_layout()

    def build_layout(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.configure(fg_color=self.colors["bg"])
        self.sidebar_buttons = {}

        self.create_sidebar()

        self.main_area = ctk.CTkScrollableFrame(
            self,
            fg_color=self.colors["bg"],
            corner_radius=0
        )
        self.main_area.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        self.show_page(self.current_page)

    def toggle_theme(self):
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"
        self.colors = THEMES[self.theme_mode]
        ctk.set_appearance_mode(self.theme_mode)
        self.build_layout()

    # Sidebar
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            width=235,
            corner_radius=0,
            fg_color=self.colors["sidebar"]
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ctk.CTkLabel(
            sidebar,
            text="AI EXAM SYSTEM",
            font=("Arial", 21, "bold"),
            text_color=self.colors["accent"]
        ).pack(pady=(32, 6))

        ctk.CTkLabel(
            sidebar,
            text="SMART EXAM MANAGEMENT",
            font=("Arial", 10),
            text_color=self.colors["muted"]
        ).pack(pady=(0, 28))

        items = [
            ("Dashboard", "dashboard"),
            ("Students", "students"),
            ("Exams", "exams"),
            ("Question Bank", "questions"),
            ("Auto Grading", "grading"),
            ("AI Analysis", "analysis"),
            ("Reports", "reports"),
        ]

        for title, page in items:
            btn = ctk.CTkButton(
                sidebar,
                text=title,
                height=43,
                corner_radius=10,
                anchor="w",
                fg_color="transparent",
                hover_color=self.colors["nav_active"],
                text_color=self.colors["text"],
                font=("Arial", 14),
                command=lambda p=page: self.show_page(p)
            )
            btn.pack(fill="x", padx=15, pady=4)
            self.sidebar_buttons[page] = btn

        ctk.CTkLabel(
            sidebar,
            text="AI Powered System\nVersion 1.5",
            text_color=self.colors["muted"],
            font=("Arial", 11)
        ).pack(side="bottom", pady=(6, 20))

        self.mode_switch = ctk.CTkSwitch(
            sidebar,
            text="الوضع الليلي" if self.theme_mode == "dark" else "الوضع النهاري",
            command=self.toggle_theme,
            text_color=self.colors["text"],
            progress_color=self.colors["primary_btn"],
            font=("Arial", 12, "bold")
        )
        if self.theme_mode == "dark":
            self.mode_switch.select()
        else:
            self.mode_switch.deselect()
        self.mode_switch.pack(side="bottom", pady=(0, 10))

    def highlight_nav(self, active_page):
        for page, btn in self.sidebar_buttons.items():
            if page == active_page:
                btn.configure(
                    fg_color=self.colors["nav_active"],
                    text_color=self.colors["text"] if self.theme_mode == "dark" else self.colors["accent"]
                )
            else:
                btn.configure(fg_color="transparent", text_color=self.colors["text"])

    # Page Navigation
    def show_page(self, page):
        self.current_page = page
        self.highlight_nav(page)

        for widget in self.main_area.winfo_children():
            widget.destroy()

        pages = {
            "dashboard": self.show_dashboard,
            "students": self.show_students,
            "exams": self.show_exams,
            "questions": self.show_questions,
            "grading": self.show_grading,
            "analysis": self.show_analysis,
            "reports": self.show_reports,
        }
        pages.get(page, self.show_dashboard)()

    # Helpers for subjects synced with students
    def get_student_subjects(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT DISTINCT department FROM students ORDER BY department ASC")
        subjects = [r[0].strip() for r in cur.fetchall() if r[0] and r[0].strip()]
        conn.close()
        return subjects

    def get_all_subjects(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT DISTINCT department FROM students
            UNION
            SELECT DISTINCT subject FROM questions
            ORDER BY 1 ASC
        """)
        subjects = [r[0].strip() for r in cur.fetchall() if r[0] and r[0].strip()]
        conn.close()
        return subjects or ["Python", "PHP", "HTML"]

    # 1. Dashboard
    def show_dashboard(self):
        ctk.CTkLabel(
            self.main_area,
            text="Dashboard",
            font=("Arial", 30, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 12))

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM students")
        total_students = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM exams")
        total_exams = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM exam_results")
        completed_exams = cur.fetchone()[0]

        cur.execute("SELECT AVG(percentage) FROM exam_results")
        avg_score = cur.fetchone()[0]
        avg_text = f"{avg_score:.1f}%" if avg_score is not None else "0%"

        cur.execute("SELECT COUNT(*) FROM questions")
        total_questions = cur.fetchone()[0]

        cur.execute("""
            SELECT s.name, s.department, r.subject, r.score, r.total_questions, r.percentage, r.grade, r.submitted_at
            FROM exam_results r
            JOIN students s ON s.id = r.student_id
            ORDER BY r.id DESC
            LIMIT 6
        """)
        recent_results = cur.fetchall()
        conn.close()

        cards = [
            ("Total Students", str(total_students)),
            ("Total Exams", str(total_exams)),
            ("Completed Exams", str(completed_exams)),
            ("Average Score", avg_text),
        ]

        cards_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        cards_frame.pack(fill="x", pady=15)

        for title, value in cards:
            card = ctk.CTkFrame(cards_frame, fg_color=self.colors["card"], corner_radius=15, height=125)
            card.pack(side="left", fill="both", expand=True, padx=6)
            card.pack_propagate(False)

            ctk.CTkLabel(card, text=title, text_color=self.colors["muted"], font=("Arial", 13)).pack(pady=(24, 6))
            ctk.CTkLabel(card, text=value, text_color=self.colors["accent"], font=("Arial", 28, "bold")).pack()

        info_box = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        info_box.pack(fill="x", pady=10)

        subjects_str = ", ".join(self.get_student_subjects()) or "None"
        ctk.CTkLabel(
            info_box,
            text=f"Question Bank: {total_questions} questions   |   Student Subjects Synced: {subjects_str}",
            font=("Arial", 13),
            text_color=self.colors["text"]
        ).pack(padx=18, pady=14, anchor="w")

        recent_box = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        recent_box.pack(fill="both", expand=True, pady=10)

        ctk.CTkLabel(
            recent_box,
            text="Recent Exam Results",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=18, pady=(14, 8))

        if not recent_results:
            ctk.CTkLabel(
                recent_box,
                text="No exam results yet. Go to Exams to assign and complete a subject-matched exam.",
                font=("Arial", 13),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=18, pady=(0, 18))
        else:
            for name, dept, subj, score, total, pct, grade, dt in recent_results:
                row = ctk.CTkFrame(recent_box, fg_color=self.colors["row"], corner_radius=10)
                row.pack(fill="x", padx=14, pady=5)
                ctk.CTkLabel(
                    row,
                    text=f"{name} ({dept})  |  Exam Subject: {subj}  |  Score: {score}/{total} ({pct:.1f}%)  |  Grade: {grade}  |  {dt}",
                    font=("Arial", 12),
                    text_color=self.colors["text"]
                ).pack(anchor="w", padx=12, pady=10)

    # 2. Students Management
    def show_students(self):
        ctk.CTkLabel(
            self.main_area,
            text="Students Management",
            font=("Arial", 28, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 15))

        form = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        form.pack(fill="x", pady=8)

        ctk.CTkLabel(
            form,
            text="Add New Student (Subject / Department drives Question Bank)",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=20, pady=(14, 8))

        self.number_entry = ctk.CTkEntry(form, placeholder_text="Student Number (e.g. STU-104)", height=40)
        self.number_entry.pack(fill="x", padx=20, pady=6)

        self.name_entry = ctk.CTkEntry(form, placeholder_text="Student Name", height=40)
        self.name_entry.pack(fill="x", padx=20, pady=6)

        dept_row = ctk.CTkFrame(form, fg_color="transparent")
        dept_row.pack(fill="x", padx=20, pady=6)

        self.department_entry = ctk.CTkEntry(
            dept_row,
            placeholder_text="Subject / Department (e.g. Python, PHP, HTML)",
            height=40
        )
        self.department_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.dept_preset = ctk.CTkOptionMenu(
            dept_row,
            values=["Python", "PHP", "HTML", "CSS", "JavaScript", "SQL"],
            command=lambda val: self._set_entry(self.department_entry, val),
            fg_color=self.colors["primary_btn"],
            button_color=self.colors["primary_hover"],
            height=40,
            width=140
        )
        self.dept_preset.pack(side="left")

        ctk.CTkButton(
            form,
            text="Add Student",
            height=40,
            fg_color=self.colors["primary_btn"],
            hover_color=self.colors["primary_hover"],
            text_color="#FFFFFF",
            command=self.add_student
        ).pack(padx=20, pady=14, fill="x")

        search_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        search_frame.pack(fill="x", pady=8)

        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search by student name, number, or subject",
            height=40
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        ctk.CTkButton(
            search_frame,
            text="Search",
            width=100,
            height=40,
            fg_color=self.colors["primary_btn"],
            hover_color=self.colors["primary_hover"],
            text_color="#FFFFFF",
            command=self.search_students
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            search_frame,
            text="Reset",
            width=80,
            height=40,
            fg_color=self.colors["row"],
            text_color=self.colors["text"],
            command=self.load_students
        ).pack(side="left")

        self.students_list = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        self.students_list.pack(fill="both", expand=True, pady=8)

        self.load_students()

    def _set_entry(self, entry, value):
        entry.delete(0, "end")
        entry.insert(0, value)

    def add_student(self):
        number = self.number_entry.get().strip()
        name = self.name_entry.get().strip()
        department = normalize_subject(self.department_entry.get())

        if not number or not name or not department:
            messagebox.showwarning("Missing Information", "Please fill in all fields.")
            return

        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO students (student_number, name, department) VALUES (?, ?, ?)",
                (number, name, department),
            )
            conn.commit()
            conn.close()

            self.number_entry.delete(0, "end")
            self.name_entry.delete(0, "end")
            self.department_entry.delete(0, "end")
            self.load_students()
            messagebox.showinfo("Success", f"Student added with subject: {department}")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "This student number already exists.")

    def load_students(self, keyword=""):
        for widget in self.students_list.winfo_children():
            widget.destroy()

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT s.id, s.student_number, s.name, s.department,
                   (SELECT COUNT(*) FROM questions q WHERE LOWER(q.subject) = LOWER(s.department))
            FROM students s
            WHERE s.name LIKE ? OR s.student_number LIKE ? OR s.department LIKE ?
            ORDER BY s.id DESC
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
        students = cur.fetchall()
        conn.close()

        ctk.CTkLabel(
            self.students_list,
            text="Registered Students & Matched Question Counts",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=14, pady=12)

        for sid, num, name, dept, q_count in students:
            row = ctk.CTkFrame(self.students_list, fg_color=self.colors["row"], corner_radius=10)
            row.pack(fill="x", padx=10, pady=5)

            info = f"ID: {sid}  |  Number: {num}  |  Name: {name}  |  Subject: {dept}  |  Questions: {q_count}"
            ctk.CTkLabel(row, text=info, font=("Arial", 12), text_color=self.colors["text"]).pack(side="left", padx=12, pady=12)

            ctk.CTkButton(
                row,
                text="Delete",
                width=75,
                fg_color=self.colors["danger"],
                hover_color=self.colors["danger_hover"],
                text_color="#FFFFFF",
                command=lambda s_id=sid: self.delete_student(s_id)
            ).pack(side="right", padx=10, pady=8)

    def search_students(self):
        self.load_students(self.search_entry.get().strip())

    def delete_student(self, student_id):
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this student?"):
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM students WHERE id = ?", (student_id,))
            conn.commit()
            conn.close()
            self.load_students()
            messagebox.showinfo("Success", "Student deleted successfully.")

    # 3. Question Bank (Synced with Students' Subjects)
    def show_questions(self):
        ctk.CTkLabel(
            self.main_area,
            text="Question Bank (Synced with Student Subjects)",
            font=("Arial", 28, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 12))

        student_subjects = self.get_student_subjects()
        all_subjects = self.get_all_subjects()

        chips_frame = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        chips_frame.pack(fill="x", pady=6)

        ctk.CTkLabel(
            chips_frame,
            text="Student Subjects:",
            font=("Arial", 13, "bold"),
            text_color=self.colors["accent"]
        ).pack(side="left", padx=14, pady=10)

        ctk.CTkButton(
            chips_frame,
            text="All",
            width=70,
            fg_color=self.colors["row"],
            text_color=self.colors["text"],
            hover_color=self.colors["primary_btn"],
            command=lambda: self.load_questions("All")
        ).pack(side="left", padx=4, pady=10)

        for subj in student_subjects:
            ctk.CTkButton(
                chips_frame,
                text=subj,
                width=90,
                fg_color=self.colors["row"],
                text_color=self.colors["text"],
                hover_color=self.colors["primary_btn"],
                command=lambda s=subj: self.load_questions(s)
            ).pack(side="left", padx=4, pady=10)

        form = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        form.pack(fill="x", pady=8)

        ctk.CTkLabel(
            form,
            text="Add New Question",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=20, pady=(14, 8))

        top_row = ctk.CTkFrame(form, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=5)

        self.q_subject_entry = ctk.CTkEntry(top_row, placeholder_text="Subject (e.g. Python, PHP, HTML)", height=38)
        self.q_subject_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        if student_subjects:
            self.q_subject_entry.insert(0, student_subjects[0])

        self.q_subject_menu = ctk.CTkOptionMenu(
            top_row,
            values=all_subjects,
            command=lambda val: self._set_entry(self.q_subject_entry, val),
            fg_color=self.colors["primary_btn"],
            button_color=self.colors["primary_hover"],
            height=38,
            width=150
        )
        self.q_subject_menu.pack(side="left", padx=(0, 8))

        self.q_correct_menu = ctk.CTkOptionMenu(
            top_row,
            values=["A", "B", "C", "D"],
            fg_color=self.colors["primary_btn"],
            button_color=self.colors["primary_hover"],
            height=38,
            width=110
        )
        self.q_correct_menu.set("A")
        self.q_correct_menu.pack(side="left")

        self.q_text_entry = ctk.CTkEntry(form, placeholder_text="Question text", height=38)
        self.q_text_entry.pack(fill="x", padx=20, pady=5)

        opts_grid = ctk.CTkFrame(form, fg_color="transparent")
        opts_grid.pack(fill="x", padx=20, pady=5)

        self.opt_a = ctk.CTkEntry(opts_grid, placeholder_text="Option A", height=36)
        self.opt_b = ctk.CTkEntry(opts_grid, placeholder_text="Option B", height=36)
        self.opt_c = ctk.CTkEntry(opts_grid, placeholder_text="Option C", height=36)
        self.opt_d = ctk.CTkEntry(opts_grid, placeholder_text="Option D", height=36)

        self.opt_a.grid(row=0, column=0, sticky="ew", padx=(0, 6), pady=4)
        self.opt_b.grid(row=0, column=1, sticky="ew", padx=(6, 0), pady=4)
        self.opt_c.grid(row=1, column=0, sticky="ew", padx=(0, 6), pady=4)
        self.opt_d.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=4)
        opts_grid.columnconfigure(0, weight=1)
        opts_grid.columnconfigure(1, weight=1)

        ctk.CTkButton(
            form,
            text="Save Question",
            height=38,
            fg_color=self.colors["primary_btn"],
            hover_color=self.colors["primary_hover"],
            text_color="#FFFFFF",
            command=self.add_question
        ).pack(padx=20, pady=12, fill="x")

        filter_row = ctk.CTkFrame(self.main_area, fg_color="transparent")
        filter_row.pack(fill="x", pady=6)

        ctk.CTkLabel(filter_row, text="Filter by Subject:", font=("Arial", 13), text_color=self.colors["muted"]).pack(side="left", padx=(0, 8))
        self.q_filter_menu = ctk.CTkOptionMenu(
            filter_row,
            values=["All"] + all_subjects,
            command=self.load_questions,
            fg_color=self.colors["primary_btn"],
            button_color=self.colors["primary_hover"],
            width=180
        )
        self.q_filter_menu.pack(side="left")

        self.questions_list = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        self.questions_list.pack(fill="both", expand=True, pady=6)

        self.load_questions("All")

    def add_question(self):
        subject = normalize_subject(self.q_subject_entry.get())
        q_text = self.q_text_entry.get().strip()
        a = self.opt_a.get().strip()
        b = self.opt_b.get().strip()
        c = self.opt_c.get().strip()
        d = self.opt_d.get().strip()
        correct = self.q_correct_menu.get()

        if not all([subject, q_text, a, b, c, d]):
            messagebox.showwarning("Missing Information", "Please fill in the subject, question, and all 4 options.")
            return

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO questions (subject, question_text, option_a, option_b, option_c, option_d, correct_option)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (subject, q_text, a, b, c, d, correct))
        conn.commit()
        conn.close()

        self.q_text_entry.delete(0, "end")
        self.opt_a.delete(0, "end")
        self.opt_b.delete(0, "end")
        self.opt_c.delete(0, "end")
        self.opt_d.delete(0, "end")

        self.load_questions(self.q_filter_menu.get())
        messagebox.showinfo("Success", f"Question added to {subject} bank.")

    def load_questions(self, subject_filter="All"):
        for widget in self.questions_list.winfo_children():
            widget.destroy()

        conn = get_connection()
        cur = conn.cursor()
        if subject_filter == "All":
            cur.execute("SELECT * FROM questions ORDER BY subject ASC, id DESC")
        else:
            cur.execute("SELECT * FROM questions WHERE LOWER(subject) = LOWER(?) ORDER BY id DESC", (subject_filter,))
        rows = cur.fetchall()
        conn.close()

        ctk.CTkLabel(
            self.questions_list,
            text=f"Questions ({len(rows)}) — Filter: {subject_filter}",
            font=("Arial", 17, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=14, pady=10)

        for q_id, subj, q_text, a, b, c, d, correct in rows:
            card = ctk.CTkFrame(self.questions_list, fg_color=self.colors["row"], corner_radius=10)
            card.pack(fill="x", padx=10, pady=5)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(8, 4))

            ctk.CTkLabel(
                top,
                text=f"[{subj}]  {q_text}",
                font=("Arial", 13, "bold"),
                text_color=self.colors["text"]
            ).pack(side="left")

            ctk.CTkButton(
                top,
                text="Delete",
                width=70,
                fg_color=self.colors["danger"],
                hover_color=self.colors["danger_hover"],
                text_color="#FFFFFF",
                command=lambda qid=q_id: self.delete_question(qid)
            ).pack(side="right")

            ctk.CTkLabel(
                card,
                text=f"A) {a}   |   B) {b}   |   C) {c}   |   D) {d}   |   Correct: {correct}",
                font=("Arial", 12),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=12, pady=(0, 10))

    def delete_question(self, q_id):
        if messagebox.askyesno("Confirm Delete", "Delete this question?"):
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("DELETE FROM questions WHERE id = ?", (q_id,))
            conn.commit()
            conn.close()
            self.load_questions(self.q_filter_menu.get())

    # 4. Exams (Automatically loads questions matching the selected student's subject)
    def show_exams(self):
        ctk.CTkLabel(
            self.main_area,
            text="Exams (Matched to Student Subject)",
            font=("Arial", 28, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 12))

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, student_number, name, department FROM students ORDER BY name ASC")
        self.exam_students = cur.fetchall()
        conn.close()

        if not self.exam_students:
            ctk.CTkLabel(
                self.main_area,
                text="Please add at least one student first.",
                font=("Arial", 16),
                text_color=self.colors["danger"]
            ).pack(pady=30)
            return

        setup = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        setup.pack(fill="x", pady=8)

        self.exam_title_entry = ctk.CTkEntry(setup, placeholder_text="Exam Title (e.g. Midterm Assessment)", height=38)
        self.exam_title_entry.pack(fill="x", padx=16, pady=(14, 8))

        student_labels = [f"{s[1]} - {s[2]} ({s[3]})" for s in self.exam_students]
        self.student_label_map = {label: s for label, s in zip(student_labels, self.exam_students)}

        row = ctk.CTkFrame(setup, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(0, 14))

        self.exam_student_menu = ctk.CTkOptionMenu(
            row,
            values=student_labels,
            command=self.load_exam_questions_for_student,
            fg_color=self.colors["primary_btn"],
            button_color=self.colors["primary_hover"],
            height=38
        )
        self.exam_student_menu.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.exam_subject_badge = ctk.CTkLabel(
            row,
            text="Subject: -",
            font=("Arial", 13, "bold"),
            text_color=self.colors["accent"]
        )
        self.exam_subject_badge.pack(side="left", padx=10)

        self.exam_questions_box = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        self.exam_questions_box.pack(fill="both", expand=True, pady=8)

        self.exam_answers = {}
        self.active_exam_questions = []

        self.load_exam_questions_for_student(student_labels[0])

    def load_exam_questions_for_student(self, selected_label):
        for widget in self.exam_questions_box.winfo_children():
            widget.destroy()

        student = self.student_label_map[selected_label]
        _, _, name, subject = student
        self.exam_subject_badge.configure(text=f"Subject: {subject}")

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT id, question_text, option_a, option_b, option_c, option_d, correct_option
            FROM questions
            WHERE LOWER(subject) = LOWER(?)
            ORDER BY id ASC
        """, (subject,))
        questions = cur.fetchall()
        conn.close()

        self.active_exam_questions = questions
        self.exam_answers = {}

        ctk.CTkLabel(
            self.exam_questions_box,
            text=f"Questions for {name} — {subject} ({len(questions)} questions)",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=16, pady=12)

        if not questions:
            ctk.CTkLabel(
                self.exam_questions_box,
                text=f"No questions found in Question Bank for '{subject}'. Add questions for {subject} first.",
                font=("Arial", 13),
                text_color="#FBBF24"
            ).pack(anchor="w", padx=16, pady=16)
            return

        for idx, (q_id, q_text, a, b, c, d, _) in enumerate(questions, start=1):
            q_card = ctk.CTkFrame(self.exam_questions_box, fg_color=self.colors["row"], corner_radius=10)
            q_card.pack(fill="x", padx=14, pady=6)

            ctk.CTkLabel(
                q_card,
                text=f"{idx}. {q_text}",
                font=("Arial", 13, "bold"),
                text_color=self.colors["text"]
            ).pack(anchor="w", padx=12, pady=(10, 6))

            var = ctk.StringVar(value="A")
            self.exam_answers[q_id] = var

            opts_frame = ctk.CTkFrame(q_card, fg_color="transparent")
            opts_frame.pack(fill="x", padx=12, pady=(0, 10))

            for letter, text in [("A", a), ("B", b), ("C", c), ("D", d)]:
                ctk.CTkRadioButton(
                    opts_frame,
                    text=f"{letter}: {text}",
                    variable=var,
                    value=letter,
                    fg_color=self.colors["accent"],
                    text_color=self.colors["text"]
                ).pack(side="left", padx=(0, 14))

        ctk.CTkButton(
            self.exam_questions_box,
            text="Submit & Auto-Grade Exam",
            height=42,
            fg_color=self.colors["primary_btn"],
            hover_color=self.colors["primary_hover"],
            text_color="#FFFFFF",
            command=self.submit_exam
        ).pack(fill="x", padx=16, pady=16)

    def submit_exam(self):
        if not self.active_exam_questions:
            return

        label = self.exam_student_menu.get()
        student_id, _, name, subject = self.student_label_map[label]
        title = self.exam_title_entry.get().strip() or f"{subject} Assessment"

        total = len(self.active_exam_questions)
        score = 0
        for q_id, _, _, _, _, _, correct_option in self.active_exam_questions:
            if self.exam_answers[q_id].get() == correct_option:
                score += 1

        percentage = (score / total) * 100
        grade = calculate_grade(percentage)
        now = datetime.now().strftime("%Y-%m-%d %H:%M")

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO exams (title, student_id, subject, created_at) VALUES (?, ?, ?, ?)",
            (title, student_id, subject, now),
        )
        exam_id = cur.lastrowid

        cur.execute("""
            INSERT INTO exam_results
            (exam_id, student_id, subject, score, total_questions, percentage, grade, submitted_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (exam_id, student_id, subject, score, total, percentage, grade, now))
        conn.commit()
        conn.close()

        messagebox.showinfo(
            "Exam Graded",
            f"Student: {name}\nSubject: {subject}\nScore: {score}/{total} ({percentage:.1f}%)\nGrade: {grade}"
        )
        self.show_page("grading")

    # 5. Auto Grading
    def show_grading(self):
        ctk.CTkLabel(
            self.main_area,
            text="Auto Grading & Results",
            font=("Arial", 28, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 12))

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT r.id, s.name, s.student_number, s.department, e.title, r.subject,
                   r.score, r.total_questions, r.percentage, r.grade, r.submitted_at
            FROM exam_results r
            JOIN students s ON s.id = r.student_id
            JOIN exams e ON e.id = r.exam_id
            ORDER BY r.id DESC
        """)
        results = cur.fetchall()
        conn.close()

        box = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        box.pack(fill="both", expand=True, pady=8)

        ctk.CTkLabel(
            box,
            text=f"Graded Submissions ({len(results)})",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=16, pady=12)

        if not results:
            ctk.CTkLabel(
                box,
                text="No submissions graded yet.",
                font=("Arial", 13),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=16, pady=16)
            return

        for r_id, name, num, dept, title, subj, score, total, pct, grade, dt in results:
            row = ctk.CTkFrame(box, fg_color=self.colors["row"], corner_radius=10)
            row.pack(fill="x", padx=12, pady=5)

            grade_color = "#F472B6" if pct >= 70 else ("#FBBF24" if pct >= 60 else "#FB7185")

            ctk.CTkLabel(
                row,
                text=f"{name} ({num}) | Dept: {dept} | Exam: {title} [{subj}] | {score}/{total} ({pct:.1f}%) | {dt}",
                font=("Arial", 12),
                text_color=self.colors["text"]
            ).pack(side="left", padx=12, pady=12)

            ctk.CTkLabel(
                row,
                text=f"Grade: {grade}",
                font=("Arial", 13, "bold"),
                text_color=grade_color
            ).pack(side="right", padx=14)

    # 6. AI Analysis
    def show_analysis(self):
        ctk.CTkLabel(
            self.main_area,
            text="AI Performance Analysis",
            font=("Arial", 28, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 12))

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT subject, COUNT(*), AVG(percentage), MIN(percentage), MAX(percentage)
            FROM exam_results
            GROUP BY subject
            ORDER BY AVG(percentage) ASC
        """)
        by_subject = cur.fetchall()

        cur.execute("""
            SELECT s.name, s.department, AVG(r.percentage), COUNT(r.id)
            FROM exam_results r
            JOIN students s ON s.id = r.student_id
            GROUP BY s.id
            ORDER BY AVG(r.percentage) ASC
        """)
        by_student = cur.fetchall()
        conn.close()

        subj_box = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        subj_box.pack(fill="x", pady=8)

        ctk.CTkLabel(
            subj_box,
            text="Subject-Level Insights",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=16, pady=12)

        if not by_subject:
            ctk.CTkLabel(
                subj_box,
                text="Complete exams to generate AI insights per subject.",
                font=("Arial", 13),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=16, pady=(0, 14))
        else:
            for subj, cnt, avg_p, min_p, max_p in by_subject:
                recommendation = (
                    "Needs remedial practice & extra MCQs."
                    if avg_p < 65
                    else ("Good progress; focus on edge cases." if avg_p < 85 else "Strong mastery.")
                )
                row = ctk.CTkFrame(subj_box, fg_color=self.colors["row"], corner_radius=10)
                row.pack(fill="x", padx=12, pady=5)
                ctk.CTkLabel(
                    row,
                    text=f"{subj}: {cnt} exams | Avg: {avg_p:.1f}% (Min {min_p:.1f}%, Max {max_p:.1f}%) — {recommendation}",
                    font=("Arial", 12),
                    text_color=self.colors["text"]
                ).pack(anchor="w", padx=12, pady=10)

        stu_box = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        stu_box.pack(fill="x", pady=8)

        ctk.CTkLabel(
            stu_box,
            text="Student-Level Recommendations",
            font=("Arial", 18, "bold"),
            text_color=self.colors["accent"]
        ).pack(anchor="w", padx=16, pady=12)

        if not by_student:
            ctk.CTkLabel(
                stu_box,
                text="No student exam history available yet.",
                font=("Arial", 13),
                text_color=self.colors["muted"]
            ).pack(anchor="w", padx=16, pady=(0, 14))
        else:
            for name, dept, avg_p, cnt in by_student:
                status = "At Risk" if avg_p < 60 else ("On Track" if avg_p < 85 else "Top Performer")
                row = ctk.CTkFrame(stu_box, fg_color=self.colors["row"], corner_radius=10)
                row.pack(fill="x", padx=12, pady=5)
                ctk.CTkLabel(
                    row,
                    text=f"{name} ({dept}) | Exams: {cnt} | Average: {avg_p:.1f}% | Status: {status}",
                    font=("Arial", 12),
                    text_color=self.colors["text"]
                ).pack(anchor="w", padx=12, pady=10)

    # 7. Reports (Visual Statistics Charts + Export)
    def show_reports(self):
        ctk.CTkLabel(
            self.main_area,
            text="Reports & Statistics",
            font=("Arial", 28, "bold"),
            text_color=self.colors["text"]
        ).pack(anchor="w", pady=(0, 12))

        actions = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        actions.pack(fill="x", pady=8)

        ctk.CTkButton(
            actions,
            text="Save Charts as PNG",
            height=40,
            fg_color=self.colors["primary_btn"],
            hover_color=self.colors["primary_hover"],
            text_color="#FFFFFF",
            command=self.save_statistics_png
        ).pack(side="left", padx=(14, 6), pady=14)

        ctk.CTkButton(
            actions,
            text="Export Results CSV",
            height=40,
            fg_color=self.colors["row"],
            text_color=self.colors["text"],
            command=self.export_csv
        ).pack(side="left", padx=6, pady=14)

        ctk.CTkButton(
            actions,
            text="Export Summary TXT",
            height=40,
            fg_color=self.colors["row"],
            text_color=self.colors["text"],
            command=self.export_txt
        ).pack(side="left", padx=6, pady=14)

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
            SELECT subject, AVG(percentage)
            FROM exam_results
            GROUP BY subject
            ORDER BY subject ASC
        """)
        subject_rows = cur.fetchall()

        cur.execute("""
            SELECT grade, COUNT(*)
            FROM exam_results
            GROUP BY grade
            ORDER BY grade ASC
        """)
        grade_rows = cur.fetchall()

        cur.execute("""
            SELECT COUNT(*), AVG(percentage), MAX(percentage), MIN(percentage)
            FROM exam_results
        """)
        total_exams, avg_all, max_all, min_all = cur.fetchone()
        conn.close()

        summary_frame = ctk.CTkFrame(self.main_area, fg_color="transparent")
        summary_frame.pack(fill="x", pady=8)

        kpis = [
            ("Completed Exams", str(total_exams or 0)),
            ("Overall Average", f"{avg_all:.1f}%" if avg_all is not None else "0%"),
            ("Highest Score", f"{max_all:.1f}%" if max_all is not None else "0%"),
            ("Lowest Score", f"{min_all:.1f}%" if min_all is not None else "0%"),
        ]
        for title, val in kpis:
            card = ctk.CTkFrame(summary_frame, fg_color=self.colors["card"], corner_radius=12, height=95)
            card.pack(side="left", fill="both", expand=True, padx=5)
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=title, font=("Arial", 12), text_color=self.colors["muted"]).pack(pady=(18, 4))
            ctk.CTkLabel(card, text=val, font=("Arial", 22, "bold"), text_color=self.colors["accent"]).pack()

        chart_container = ctk.CTkFrame(self.main_area, fg_color=self.colors["card"], corner_radius=15)
        chart_container.pack(fill="both", expand=True, pady=8)

        if not subject_rows:
            self._current_fig = None
            ctk.CTkLabel(
                chart_container,
                text="لا توجد نتائج اختبارات بعد لرسم الإحصائيات.\nأكمل اختباراً من قسم Exams ثم ارجع هنا.",
                font=("Arial", 15),
                text_color=self.colors["muted"]
            ).pack(pady=60)
            return

        fig = Figure(figsize=(10.5, 4.4), dpi=100, facecolor=self.colors["chart_bg"])

        ax1 = fig.add_subplot(121, facecolor=self.colors["chart_plot"])
        subjects = [r[0] for r in subject_rows]
        avgs = [r[1] for r in subject_rows]
        subject_colors = ["#881337", "#F472B6", "#9F1239", "#F9A8D4", "#BE123C", "#FBCFE8"]
        bars1 = ax1.bar(subjects, avgs, color=[subject_colors[i % len(subject_colors)] for i in range(len(subjects))])
        ax1.set_title("Avg Score by Subject (%)", color=self.colors["chart_text"], fontsize=12, pad=10)
        ax1.set_ylim(0, 105)
        ax1.tick_params(colors=self.colors["chart_text"])
        for bar, val in zip(bars1, avgs):
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                val + 2,
                f"{val:.1f}%",
                ha="center",
                va="bottom",
                color=self.colors["chart_text"],
                fontsize=9,
            )

        ax2 = fig.add_subplot(122, facecolor=self.colors["chart_plot"])
        grades = [r[0] for r in grade_rows]
        counts = [r[1] for r in grade_rows]
        grade_color_map = {
            "A": "#F472B6",
            "B": "#F9A8D4",
            "C": "#E11D48",
            "D": "#9F1239",
            "F": "#4C0519",
        }
        bar_colors = [grade_color_map.get(g, self.colors["primary_btn"]) for g in grades]
        bars2 = ax2.bar(grades, counts, color=bar_colors)
        ax2.set_title("Grades Distribution", color=self.colors["chart_text"], fontsize=12, pad=10)
        ax2.tick_params(colors=self.colors["chart_text"])
        ax2.yaxis.get_major_locator().set_params(integer=True)
        for bar, val in zip(bars2, counts):
            ax2.text(
                bar.get_x() + bar.get_width() / 2,
                val + 0.05,
                str(val),
                ha="center",
                va="bottom",
                color=self.colors["chart_text"],
                fontsize=9,
            )

        fig.tight_layout(pad=2.2)
        self._current_fig = fig

        canvas = FigureCanvasTkAgg(fig, master=chart_container)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=14, pady=14)

    def save_statistics_png(self):
        if not getattr(self, "_current_fig", None):
            messagebox.showwarning("No Data", "لا توجد رسوم إحصائية لحفظها حالياً.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png")],
            initialfile="exam_statistics.png"
        )
        if path:
            self._current_fig.savefig(path, dpi=150, facecolor=self.colors["chart_bg"])
            messagebox.showinfo("Saved", f"تم حفظ صورة الإحصائيات في:\n{path}")

    def fetch_report_rows(self):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            SELECT s.student_number, s.name, s.department, e.title, r.subject,
                   r.score, r.total_questions, r.percentage, r.grade, r.submitted_at
            FROM exam_results r
            JOIN students s ON s.id = r.student_id
            JOIN exams e ON e.id = r.exam_id
            ORDER BY r.id DESC
        """)
        rows = cur.fetchall()
        conn.close()
        return rows

    def build_report_text(self):
        rows = self.fetch_report_rows()
        lines = [
            "AI EXAM MANAGEMENT SYSTEM - REPORT",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "-" * 75,
        ]
        if not rows:
            lines.append("No exam results recorded yet.")
            return "\n".join(lines)

        for num, name, dept, title, subj, score, total, pct, grade, dt in rows:
            lines.append(
                f"{num} | {name} | Dept: {dept} | Exam: {title} | Subject: {subj} | "
                f"Score: {score}/{total} ({pct:.1f}%) | Grade: {grade} | {dt}"
            )
        return "\n".join(lines)

    def export_csv(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile="exam_report.csv"
        )
        if not path:
            return

        rows = self.fetch_report_rows()
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow([
                "Student Number", "Student Name", "Department", "Exam Title",
                "Subject", "Score", "Total Questions", "Percentage", "Grade", "Submitted At"
            ])
            writer.writerows(rows)

        messagebox.showinfo("Exported", f"CSV report saved to:\n{path}")

    def export_txt(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt")],
            initialfile="exam_summary.txt"
        )
        if not path:
            return

        with open(path, "w", encoding="utf-8") as f:
            f.write(self.build_report_text())

        messagebox.showinfo("Exported", f"TXT summary saved to:\n{path}")


if __name__ == "__main__":
    app = ExamSystem()
    app.mainloop()