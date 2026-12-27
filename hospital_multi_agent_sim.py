import json
import random
import sqlite3
import threading
import time
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk


DB_FILE = "hospital_simulation.db"


class HospitalDatabase:
    def __init__(self, db_path: str = DB_FILE):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS cases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT,
                patient_name TEXT,
                age INTEGER,
                gender TEXT,
                symptoms TEXT,
                allergies TEXT,
                triage_level TEXT,
                department TEXT,
                diagnosis TEXT,
                lab_report TEXT,
                pharmacy_plan TEXT,
                transcript_json TEXT
            )
            """
        )
        self.conn.commit()

    def save_case(self, data: dict) -> int:
        cur = self.conn.cursor()
        cur.execute(
            """
            INSERT INTO cases (
                created_at, patient_name, age, gender, symptoms, allergies,
                triage_level, department, diagnosis, lab_report, pharmacy_plan, transcript_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["created_at"],
                data["patient_name"],
                data["age"],
                data["gender"],
                data["symptoms"],
                data["allergies"],
                data["triage_level"],
                data["department"],
                data["diagnosis"],
                data["lab_report"],
                data["pharmacy_plan"],
                json.dumps(data["transcript"], ensure_ascii=False),
            ),
        )
        self.conn.commit()
        return cur.lastrowid

    def fetch_cases(self):
        cur = self.conn.cursor()
        cur.execute(
            """
            SELECT id, created_at, patient_name, age, triage_level, department, diagnosis
            FROM cases ORDER BY id DESC
            """
        )
        return cur.fetchall()

    def fetch_case_by_id(self, case_id: int):
        cur = self.conn.cursor()
        cur.execute("SELECT * FROM cases WHERE id = ?", (case_id,))
        return cur.fetchone()


class MedicalAgentsEngine:
    """محرك متعدد الوكلاء (Triage, Doctor, Lab, Pharmacy, Supervisor)."""

    @staticmethod
    def triage_agent(patient: dict) -> dict:
        symptoms = patient["symptoms"].lower()
        age = patient["age"]

        if any(k in symptoms for k in ["صدر", "تنفس", "إغماء", "نزيف", "جلطة", "chest", "stroke"]):
            level, dept, note = "حرج (CRITICAL)", "الطوارئ والإنعاش", "أولوية قصوى - تحويل فوري للطبيب المناوب."
        elif any(k in symptoms for k in ["حرارة", "ألم شديد", "استفراغ", "جفاف", "التهاب"]):
            level, dept, note = "مستعجل (URGENT)", "الباطنية / الطوارئ", "يحتاج تقييم خلال 15-30 دقيقة."
        else:
            level, dept, note = "عادي (ROUTINE)", "العيادات الخارجية", "حالة مستقرة - فحص روتيني."

        if age >= 65 and level == "عادي (ROUTINE)":
            level = "مستعجل (URGENT)"
            note += " (تم رفع الأولوية بسبب العمر)."

        return {"level": level, "department": dept, "note": note}

    @staticmethod
    def lab_agent(patient: dict, triage: dict) -> dict:
        cbc = round(random.uniform(11.2, 16.5), 1)
        wbc = round(random.uniform(4.5, 16.8), 1)
        crp = random.choice(["سلبي", "مرتفع قليلاً", "مرتفع بوضوح"])
        xray = "لا توجد كتل واضحة"
        if "تنفس" in patient["symptoms"] or "صدر" in patient["symptoms"]:
            xray = random.choice(["ظل التهابي خفيف في الفص السفلي", "تضخم بسيط في القلب - يحتاج متابعة", "رئتان طبيعيتان"])
        return {
            "cbc": f"{cbc} g/dL",
            "wbc": f"{wbc} x10^9/L",
            "crp": crp,
            "xray": xray,
            "summary": f"CBC={cbc} g/dL, WBC={wbc}, CRP={crp}, الأشعة: {xray}",
        }

    @staticmethod
    def doctor_agent(patient: dict, triage: dict, lab: dict) -> dict:
        symptoms = patient["symptoms"]
        if "صدر" in symptoms or "تنفس" in symptoms:
            diagnosis = "اشتباه التهاب رئوي حاد / متلازمة قلبية تستدعي استبعاد الجلطة"
            meds = ["أزيثرومايسين 500mg", "أكسجين داعم عند الحاجة", "أسبرين 81mg (بعد استبعاد النزيف)"]
        elif "حرارة" in symptoms or "التهاب" in symptoms:
            diagnosis = "عدوى جرثومية أو فيروسية مصحوبة باستجابة التهابية"
            meds = ["باراسيتامول 500mg", "أموكسيسيلين/كلافولانات 875mg", "إماهة فموية"]
        else:
            diagnosis = "إجهاد عام / اضطراب هضمي بسيط"
            meds = ["محلول إماهة", "مضاد حموضة", "راحة ومتابعة"]

        return {
            "diagnosis": diagnosis,
            "meds": meds,
            "advice": f"متابعة في قسم {triage['department']} وإعادة التقييم خلال 24 ساعة.",
        }

    @staticmethod
    def pharmacy_agent(patient: dict, doctor: dict) -> dict:
        allergies = patient["allergies"].lower()
        approved = []
        warnings = []

        for med in doctor["meds"]:
            med_l = med.lower()
            if ("بنسلين" in allergies or "penicillin" in allergies) and "أموكسيسيلين" in med_l:
                warnings.append(f"تم استبعاد ({med}) بسبب حساسية البنسلين!")
                approved.append("كلاريثروميسين 500mg (بديل آمن)")
            elif ("أسبرين" in allergies or "aspirin" in allergies) and "أسبرين" in med_l:
                warnings.append(f"تم استبعاد ({med}) بسبب حساسية الأسبرين!")
                approved.append("كلوبيدوجريل 75mg (بديل مقترح)")
            else:
                approved.append(med)

        if not warnings:
            warnings.append("لا يوجد تعارض دوائي أو حساسية مسجلة.")

        return {"approved_meds": approved, "warnings": warnings}


class HospitalSimulationApp:
    AGENT_COLORS = {
        "Triage": "#0ea5e9",
        "Lab": "#8b5cf6",
        "Doctor": "#10b981",
        "Pharmacy": "#f59e0b",
        "Supervisor": "#ef4444",
    }

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Multi-Agent Medical Simulation — محاكاة المستشفى الذكي")
        self.root.geometry("1220x760")
        self.root.configure(bg="#0f172a")

        self.db = HospitalDatabase()
        self.current_transcript = []
        self.last_report_data = None
        self.is_running = False

        self._setup_styles()
        self._build_ui()
        self._refresh_history()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background="#0f172a", borderwidth=0)
        style.configure("TNotebook.Tab", background="#1e293b", foreground="#e2e8f0", padding=[14, 8])
        style.map("TNotebook.Tab", background=[("selected", "#0284c7")], foreground=[("selected", "#ffffff")])
        style.configure("Treeview", background="#1e293b", foreground="#f8fafc", fieldbackground="#1e293b", rowheight=28)
        style.configure("Treeview.Heading", background="#334155", foreground="#ffffff")

    def _build_ui(self):
        # شريط علوي
        header = tk.Frame(self.root, bg="#111827", padx=16, pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="🏥 Multi-Agent Medical Simulation",
            font=("Segoe UI", 16, "bold"),
            fg="#38bdf8",
            bg="#111827",
        ).pack(side="left")

        self.status_lbl = tk.Label(
            header,
            text="الحالة: جاهز للمحاكاة",
            font=("Segoe UI", 10, "bold"),
            fg="#34d399",
            bg="#111827",
        )
        self.status_lbl.pack(side="right")

        # التبويبات الرئيسية
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=12, pady=10)

        self.tab_sim = tk.Frame(self.notebook, bg="#0f172a")
        self.tab_ehr = tk.Frame(self.notebook, bg="#0f172a")
        self.tab_stats = tk.Frame(self.notebook, bg="#0f172a")

        self.notebook.add(self.tab_sim, text="  غرفة المحاكاة الحية  ")
        self.notebook.add(self.tab_ehr, text="  السجلات والتقارير (EHR)  ")
        self.notebook.add(self.tab_stats, text="  لوحة المؤشرات  ")

        self._build_simulation_tab()
        self._build_ehr_tab()
        self._build_stats_tab()

    def _build_simulation_tab(self):
        container = tk.Frame(self.tab_sim, bg="#0f172a")
        container.pack(fill="both", expand=True, padx=8, pady=8)

        # العمود الأيسر: بيانات المريض والتحكم
        left = tk.LabelFrame(
            container,
            text=" بوابة استقبال المريض ",
            font=("Segoe UI", 11, "bold"),
            fg="#e2e8f0",
            bg="#1e293b",
            padx=12,
            pady=12,
            width=340,
        )
        left.pack(side="left", fill="y", padx=(0, 8))
        left.pack_propagate(False)

        def add_field(label, default=""):
            tk.Label(left, text=label, fg="#cbd5e1", bg="#1e293b", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 2))
            ent = tk.Entry(left, bg="#0f172a", fg="#f8fafc", insertbackground="#ffffff", relief="flat", font=("Segoe UI", 10))
            ent.insert(0, default)
            ent.pack(fill="x", ipady=5)
            return ent

        self.ent_name = add_field("اسم المريض", "سامي منصور")
        self.ent_age = add_field("العمر", "58")

        tk.Label(left, text="الجنس", fg="#cbd5e1", bg="#1e293b", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 2))
        self.cmb_gender = ttk.Combobox(left, values=["ذكر", "أنثى"], state="readonly")
        self.cmb_gender.set("ذكر")
        self.cmb_gender.pack(fill="x", ipady=3)

        self.ent_allergies = add_field("الحساسية الدوائية", "بنسلين")

        tk.Label(left, text="الأعراض / الشكوى", fg="#cbd5e1", bg="#1e293b", font=("Segoe UI", 9)).pack(anchor="w", pady=(6, 2))
        self.txt_symptoms = tk.Text(left, height=4, bg="#0f172a", fg="#f8fafc", insertbackground="#ffffff", relief="flat", font=("Segoe UI", 10))
        self.txt_symptoms.insert("1.0", "ألم في الصدر وضيق تنفس مع حرارة خفيفة")
        self.txt_symptoms.pack(fill="x")

        tk.Button(
            left,
            text="🎲 توليد حالة عشوائية",
            command=self._fill_random_case,
            bg="#334155",
            fg="#f8fafc",
            relief="flat",
            pady=7,
            cursor="hand2",
        ).pack(fill="x", pady=(14, 6))

        self.btn_run = tk.Button(
            left,
            text="▶ تشغيل محاكاة الوكلاء",
            command=self._start_simulation_thread,
            bg="#0284c7",
            fg="#ffffff",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            pady=9,
            cursor="hand2",
        )
        self.btn_run.pack(fill="x", pady=4)

        tk.Button(
            left,
            text="💾 تصدير آخر تقرير (TXT)",
            command=self._export_last_report,
            bg="#059669",
            fg="#ffffff",
            relief="flat",
            pady=7,
            cursor="hand2",
        ).pack(fill="x", pady=4)

        # العمود الأيمن: مسار الأقسام + محادثة الوكلاء الحية
        right = tk.Frame(container, bg="#0f172a")
        right.pack(side="right", fill="both", expand=True)

        stages_frame = tk.Frame(right, bg="#1e293b", padx=10, pady=8)
        stages_frame.pack(fill="x", pady=(0, 8))
        tk.Label(stages_frame, text="مسار الوكلاء:", fg="#94a3b8", bg="#1e293b", font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))

        self.stage_badges = {}
        for key, label in [
            ("Triage", "1. الفرز"),
            ("Lab", "2. المختبر"),
            ("Doctor", "3. الطبيب"),
            ("Pharmacy", "4. الصيدلية"),
            ("Supervisor", "5. المشرف"),
        ]:
            lbl = tk.Label(stages_frame, text=label, bg="#334155", fg="#e2e8f0", padx=10, pady=4, font=("Segoe UI", 9, "bold"))
            lbl.pack(side="left", padx=4)
            self.stage_badges[key] = lbl

        console_box = tk.LabelFrame(
            right,
            text=" الحوار المباشر بين الوكلاء (Multi-Agent Console) ",
            font=("Segoe UI", 11, "bold"),
            fg="#e2e8f0",
            bg="#1e293b",
            padx=10,
            pady=10,
        )
        console_box.pack(fill="both", expand=True)

        self.console = tk.Text(console_box, bg="#090d16", fg="#e2e8f0", font=("Consolas", 10), wrap="word", relief="flat")
        self.console.pack(fill="both", expand=True)

        for agent, color in self.AGENT_COLORS.items():
            self.console.tag_configure(agent, foreground=color, font=("Consolas", 10, "bold"))

    def _build_ehr_tab(self):
        frame = tk.Frame(self.tab_ehr, bg="#0f172a", padx=10, pady=10)
        frame.pack(fill="both", expand=True)

        cols = ("id", "created_at", "name", "age", "triage", "dept", "diagnosis")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=12)
        headings = {
            "id": "#",
            "created_at": "الوقت",
            "name": "المريض",
            "age": "العمر",
            "triage": "الخطورة",
            "dept": "القسم",
            "diagnosis": "التشخيص",
        }
        for c in cols:
            self.tree.heading(c, text=headings[c])
            self.tree.column(c, width=120 if c != "diagnosis" else 340)
        self.tree.pack(fill="x", pady=(0, 10))
        self.tree.bind("<<TreeviewSelect>>", self._on_case_select)

        self.ehr_details = tk.Text(frame, height=14, bg="#1e293b", fg="#f8fafc", font=("Consolas", 10), wrap="word")
        self.ehr_details.pack(fill="both", expand=True)

    def _build_stats_tab(self):
        frame = tk.Frame(self.tab_stats, bg="#0f172a", padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        self.kpi_cards = {}
        cards_row = tk.Frame(frame, bg="#0f172a")
        cards_row.pack(fill="x")

        for key, title, color in [
            ("total", "إجمالي الحالات", "#38bdf8"),
            ("critical", "حالات حرجة", "#ef4444"),
            ("urgent", "حالات مستعجلة", "#f59e0b"),
            ("routine", "حالات عادية", "#10b981"),
        ]:
            card = tk.Frame(cards_row, bg="#1e293b", padx=20, pady=18)
            card.pack(side="left", expand=True, fill="x", padx=8)
            tk.Label(card, text=title, fg="#94a3b8", bg="#1e293b", font=("Segoe UI", 10)).pack()
            val = tk.Label(card, text="0", fg=color, bg="#1e293b", font=("Segoe UI", 24, "bold"))
            val.pack(pady=(6, 0))
            self.kpi_cards[key] = val

    def _fill_random_case(self):
        samples = [
            ("ليلى أحمد", 29, "أنثى", "لا يوجد", "حرارة مرتفعة والتهاب حلق شديد مع تعب عام"),
            ("عمر حسن", 71, "ذكر", "أسبرين", "ألم مفاجئ في الصدر وضيق تنفس"),
            ("مراد علي", 35, "ذكر", "بنسلين", "استفراغ متكرر وألم في البطن بعد وجبة"),
            ("هدى سالم", 22, "أنثى", "لا يوجد", "صداع خفيف وإرهاق من الدراسة"),
        ]
        name, age, gender, allergy, sym = random.choice(samples)
        self.ent_name.delete(0, "end")
        self.ent_name.insert(0, name)
        self.ent_age.delete(0, "end")
        self.ent_age.insert(0, str(age))
        self.cmb_gender.set(gender)
        self.ent_allergies.delete(0, "end")
        self.ent_allergies.insert(0, allergy)
        self.txt_symptoms.delete("1.0", "end")
        self.txt_symptoms.insert("1.0", sym)

    def _set_stage(self, active_key: str):
        for k, lbl in self.stage_badges.items():
            if k == active_key:
                lbl.configure(bg=self.AGENT_COLORS[k], fg="#ffffff")
            else:
                lbl.configure(bg="#334155", fg="#cbd5e1")

    def _log(self, agent: str, message: str):
        ts = datetime.now().strftime("%H:%M:%S")
        self.current_transcript.append({"time": ts, "agent": agent, "message": message})
        self.console.insert("end", f"[{ts}] ", "Supervisor")
        self.console.insert("end", f"{agent}: ", agent)
        self.console.insert("end", f"{message}\n\n")
        self.console.see("end")

    def _start_simulation_thread(self):
        if self.is_running:
            return
        try:
            age = int(self.ent_age.get().strip())
        except ValueError:
            messagebox.showerror("خطأ", "يرجى إدخال عمر صحيح بالأرقام.")
            return

        patient = {
            "name": self.ent_name.get().strip() or "مريض مجهول",
            "age": age,
            "gender": self.cmb_gender.get(),
            "allergies": self.ent_allergies.get().strip() or "لا يوجد",
            "symptoms": self.txt_symptoms.get("1.0", "end").strip() or "أعراض عامة",
        }

        self.is_running = True
        self.btn_run.configure(state="disabled")
        self.status_lbl.configure(text="الحالة: جاري تشغيل الوكلاء...", fg="#facc15")
        self.console.delete("1.0", "end")
        self.current_transcript = []

        threading.Thread(target=self._run_simulation, args=(patient,), daemon=True).start()

    def _run_simulation(self, patient: dict):
        def ui(fn, *args):
            self.root.after(0, lambda: fn(*args))

        ui(self._set_stage, "Triage")
        ui(self._log, "Triage", f"استقبال المريض {patient['name']} ({patient['age']} سنة). جاري الفرز...")
        time.sleep(0.8)
        triage = MedicalAgentsEngine.triage_agent(patient)
        ui(self._log, "Triage", f"الخطورة: {triage['level']} | القسم: {triage['department']} | {triage['note']}")

        ui(self._set_stage, "Lab")
        ui(self._log, "Lab", "تم استلام طلب الفحوصات من الطبيب. جاري تحليل CBC والأشعة...")
        time.sleep(0.9)
        lab = MedicalAgentsEngine.lab_agent(patient, triage)
        ui(self._log, "Lab", f"نتائج المختبر: {lab['summary']}")

        ui(self._set_stage, "Doctor")
        ui(self._log, "Doctor", "مراجعة الفرز ونتائج المختبر لصياغة التشخيص...")
        time.sleep(0.9)
        doctor = MedicalAgentsEngine.doctor_agent(patient, triage, lab)
        ui(self._log, "Doctor", f"التشخيص المبدئي: {doctor['diagnosis']} | الخطة: {', '.join(doctor['meds'])}")

        ui(self._set_stage, "Pharmacy")
        ui(self._log, "Pharmacy", f"تدقيق الوصفة مقابل الحساسية ({patient['allergies']})...")
        time.sleep(0.8)
        pharmacy = MedicalAgentsEngine.pharmacy_agent(patient, doctor)
        ui(
            self._log,
            "Pharmacy",
            f"الأدوية المعتمدة: {', '.join(pharmacy['approved_meds'])} | ملاحظات: {' | '.join(pharmacy['warnings'])}",
        )

        ui(self._set_stage, "Supervisor")
        record = {
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "patient_name": patient["name"],
            "age": patient["age"],
            "gender": patient["gender"],
            "symptoms": patient["symptoms"],
            "allergies": patient["allergies"],
            "triage_level": triage["level"],
            "department": triage["department"],
            "diagnosis": doctor["diagnosis"],
            "lab_report": lab["summary"],
            "pharmacy_plan": f"{', '.join(pharmacy['approved_meds'])} ({' | '.join(pharmacy['warnings'])})",
            "transcript": self.current_transcript,
        }
        case_id = self.db.save_case(record)
        self.last_report_data = {"id": case_id, **record}
        ui(self._log, "Supervisor", f"تم اعتماد الحالة وحفظها في قاعدة البيانات برقم #{case_id}.")

        def finish():
            self.is_running = False
            self.btn_run.configure(state="normal")
            self.status_lbl.configure(text=f"الحالة: مكتملة (سجل #{case_id})", fg="#34d399")
            self._refresh_history()

        ui(finish)

    def _refresh_history(self):
        rows = self.db.fetch_cases()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in rows:
            self.tree.insert("", "end", values=r)

        total = len(rows)
        critical = sum(1 for r in rows if "حرج" in (r[4] or ""))
        urgent = sum(1 for r in rows if "مستعجل" in (r[4] or ""))
        routine = total - critical - urgent

        self.kpi_cards["total"].configure(text=str(total))
        self.kpi_cards["critical"].configure(text=str(critical))
        self.kpi_cards["urgent"].configure(text=str(urgent))
        self.kpi_cards["routine"].configure(text=str(routine))

    def _on_case_select(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        case_id = self.tree.item(sel[0])["values"][0]
        row = self.db.fetch_case_by_id(case_id)
        if not row:
            return
        (
            _id, created_at, name, age, gender, symptoms, allergies,
            triage, dept, diagnosis, lab, pharmacy, transcript_json,
        ) = row
        transcript = json.loads(transcript_json or "[]")
        lines = [
            f"سجل رقم: #{_id} | التاريخ: {created_at}",
            f"المريض: {name} | العمر: {age} | الجنس: {gender} | الحساسية: {allergies}",
            f"الأعراض: {symptoms}",
            f"الفرز: {triage} | القسم: {dept}",
            f"التشخيص: {diagnosis}",
            f"المختبر: {lab}",
            f"الصيدلية: {pharmacy}",
            "-" * 70,
            "سجل حوار الوكلاء:",
        ]
        for t in transcript:
            lines.append(f"[{t['time']}] {t['agent']}: {t['message']}")

        self.ehr_details.delete("1.0", "end")
        self.ehr_details.insert("1.0", "\n".join(lines))

    def _export_last_report(self):
        if not self.last_report_data:
            messagebox.showinfo("تنبيه", "شغّل محاكاة أولاً لتصدير تقرير.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"report_case_{self.last_report_data['id']}.txt",
            filetypes=[("Text files", "*.txt")],
        )
        if not path:
            return
        d = self.last_report_data
        content = (
            f"تقرير محاكاة المستشفى الذكي - سجل #{d['id']}\n"
            f"التاريخ: {d['created_at']}\n"
            f"المريض: {d['patient_name']} ({d['age']} سنة - {d['gender']})\n"
            f"الحساسية: {d['allergies']}\n"
            f"الأعراض: {d['symptoms']}\n"
            f"الفرز: {d['triage_level']} - {d['department']}\n"
            f"المختبر: {d['lab_report']}\n"
            f"التشخيص: {d['diagnosis']}\n"
            f"الصيدلية: {d['pharmacy_plan']}\n"
        )
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("تم", "تم حفظ التقرير بنجاح.")


if __name__ == "__main__":
    root = tk.Tk()
    app = HospitalSimulationApp(root)
    root.mainloop()
