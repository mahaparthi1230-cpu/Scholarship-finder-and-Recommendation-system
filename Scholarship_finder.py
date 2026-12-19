import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

DB = "scholarship_finder.db"

COURSES = ["Engineering", "Arts and Science", "Medical"]
CASTES = ["General", "SC/ST", "OBC", "BC", "MBC"]
GENDERS = ["Male", "Female", "Others"]

# ============================================================
# 25 SCHOLARSHIPS
# name, course, caste, gender, minimum_marks, amount, income_limit
# ============================================================

SCHOLARSHIPS = [
    ("National Merit Scholarship", "Engineering", "General", "All", 75, 50000, 800000),
    ("National Merit Scholarship", "Arts and Science", "General", "All", 75, 50000, 800000),
    ("National Merit Scholarship", "Medical", "General", "All", 75, 50000, 800000),

    ("State Engineering Scholarship", "Engineering", "All", "All", 60, 30000, 600000),
    ("State Arts Scholarship", "Arts and Science", "All", "All", 60, 25000, 600000),
    ("State Medical Scholarship", "Medical", "All", "All", 60, 35000, 600000),

    ("SC/ST Student Scholarship", "Engineering", "SC/ST", "All", 50, 40000, None),
    ("SC/ST Student Scholarship", "Arts and Science", "SC/ST", "All", 50, 40000, None),
    ("SC/ST Student Scholarship", "Medical", "SC/ST", "All", 50, 40000, None),

    ("OBC Student Scholarship", "Engineering", "OBC", "All", 60, 35000, None),
    ("OBC Student Scholarship", "Arts and Science", "OBC", "All", 60, 30000, None),
    ("OBC Student Scholarship", "Medical", "OBC", "All", 60, 35000, None),

    ("BC Student Scholarship", "Engineering", "BC", "All", 60, 30000, None),
    ("BC Student Scholarship", "Arts and Science", "BC", "All", 60, 30000, None),
    ("BC Student Scholarship", "Medical", "BC", "All", 60, 30000, None),

    ("MBC Student Scholarship", "Engineering", "MBC", "All", 55, 30000, None),
    ("MBC Student Scholarship", "Arts and Science", "MBC", "All", 55, 30000, None),
    ("MBC Student Scholarship", "Medical", "MBC", "All", 55, 30000, None),

    ("Girl Student Scholarship", "Engineering", "All", "Female", 60, 35000, None),
    ("Girl Student Scholarship", "Arts and Science", "All", "Female", 60, 35000, None),
    ("Girl Student Scholarship", "Medical", "All", "Female", 60, 35000, None),

    ("Academic Excellence Award", "Engineering", "All", "All", 85, 60000, None),
    ("Academic Excellence Award", "Arts and Science", "All", "All", 85, 60000, None),

    ("First Generation Student Scholarship", "Medical", "All", "All", 65, 30000, None),
    ("First Generation Student Scholarship", "Engineering", "All", "All", 65, 30000, None)
]


# ============================================================
# DATABASE
# ============================================================

def database():
    con = sqlite3.connect(DB)
    cur = con.cursor()

    cur.execute("DROP TABLE IF EXISTS scholarships")

    cur.execute("""
        CREATE TABLE scholarships(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            course TEXT,
            caste TEXT,
            gender TEXT,
            marks REAL,
            amount INTEGER,
            income_limit REAL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student TEXT,
            scholarship TEXT,
            course TEXT,
            marks REAL,
            income REAL,
            caste TEXT,
            gender TEXT,
            date TEXT
        )
    """)

    cur.executemany("""
        INSERT INTO scholarships
        (name,course,caste,gender,marks,amount,income_limit)
        VALUES(?,?,?,?,?,?,?)
    """, SCHOLARSHIPS)

    con.commit()
    con.close()


def scholarships():
    con = sqlite3.connect(DB)
    rows = con.execute("""
        SELECT id,name,course,caste,gender,marks,amount,income_limit
        FROM scholarships ORDER BY id
    """).fetchall()
    con.close()
    return rows


def save_history(student, scholarship, course, marks, income, caste, gender):
    con = sqlite3.connect(DB)
    con.execute("""
        INSERT INTO history
        (student,scholarship,course,marks,income,caste,gender,date)
        VALUES(?,?,?,?,?,?,?,?)
    """, (
        student, scholarship, course, marks, income,
        caste, gender, datetime.now().strftime("%d-%m-%Y %H:%M")
    ))
    con.commit()
    con.close()


def history():
    con = sqlite3.connect(DB)
    rows = con.execute("""
        SELECT student,scholarship,course,marks,income,caste,gender,date
        FROM history ORDER BY id DESC
    """).fetchall()
    con.close()
    return rows


# ============================================================
# APPLICATION
# ============================================================

class App:

    def __init__(self, root):
        self.root = root
        root.title("🎓 Scholarship Finder")
        root.geometry("1200x750")
        root.minsize(950, 600)
        root.configure(bg="#eef3f8")

        database()
        self.style()
        self.header()
        self.nav()

        self.container = tk.Frame(root, bg="#eef3f8")
        self.container.pack(fill="both", expand=True)

        self.pages = {}
        self.dashboard()
        self.find_page()
        self.database_page()
        self.history_page()

        self.show("Dashboard")

    # ========================================================
    # STYLE
    # ========================================================

    def style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure(
            "Treeview",
            background="white",
            fieldbackground="white",
            foreground="#263238",
            rowheight=32,
            font=("Arial", 10)
        )
        s.configure(
            "Treeview.Heading",
            background="#263b55",
            foreground="white",
            font=("Arial", 10, "bold")
        )
        s.map(
            "Treeview",
            background=[("selected", "#dbeafe")],
            foreground=[("selected", "#111827")]
        )

    # ========================================================
    # HEADER
    # ========================================================

    def header(self):
        h = tk.Frame(self.root, bg="#263b55", height=75)
        h.pack(fill="x")
        h.pack_propagate(False)

        tk.Label(
            h,
            text="🎓 Scholarship Finder",
            bg="#263b55",
            fg="white",
            font=("Arial", 23, "bold")
        ).pack(side="left", padx=30)

        tk.Label(
            h,
            text="Smart Scholarship Recommendation System",
            bg="#263b55",
            fg="#dbe7f3",
            font=("Arial", 11)
        ).pack(side="right", padx=30)

    # ========================================================
    # NAVIGATION
    # ========================================================

    def nav(self):
        n = tk.Frame(self.root, bg="white", height=50)
        n.pack(fill="x")
        n.pack_propagate(False)

        for text, page in [
            ("Dashboard", "Dashboard"),
            ("Find Scholarships", "Find"),
            ("Scholarship Database", "Database"),
            ("History", "History")
        ]:
            tk.Button(
                n,
                text=text,
                command=lambda p=page: self.show(p),
                bg="white",
                fg="#263b55",
                bd=0,
                font=("Arial", 10, "bold"),
                padx=20,
                activebackground="#e8eef5"
            ).pack(side="left", pady=10)

    # ========================================================
    # PAGE CONTROL
    # ========================================================

    def show(self, page):
        for p in self.pages.values():
            p.pack_forget()

        self.pages[page].pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        if page == "Dashboard":
            self.update_dashboard()
        elif page == "Database":
            self.load_database()
        elif page == "History":
            self.load_history()

    # ========================================================
    # DASHBOARD
    # ========================================================

    def dashboard(self):
        p = tk.Frame(self.container, bg="#eef3f8")
        self.pages["Dashboard"] = p

        tk.Label(
            p,
            text="Scholarship Dashboard",
            bg="#eef3f8",
            fg="#263b55",
            font=("Arial", 24, "bold")
        ).pack(anchor="w")

        tk.Label(
            p,
            text="Find scholarships according to student eligibility.",
            bg="#eef3f8",
            fg="#68737d",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(4, 20))

        cards = tk.Frame(p, bg="#eef3f8")
        cards.pack(fill="x")

        self.total = self.card(
            cards, "Total Scholarships", "25", "#2563eb"
        )
        self.courses = self.card(
            cards, "Available Courses", "3", "#16a34a"
        )
        self.maximum = self.card(
            cards, "Maximum Award", "₹60,000", "#7c3aed"
        )

        tk.Label(
            p,
            text="Course Categories",
            bg="#eef3f8",
            fg="#263b55",
            font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=(35, 15))

        row = tk.Frame(p, bg="#eef3f8")
        row.pack(fill="x")

        for name, icon in [
            ("Engineering", "⚙"),
            ("Arts and Science", "📚"),
            ("Medical", "🏥")
        ]:
            box = tk.Frame(
                row,
                bg="white",
                bd=1,
                relief="solid",
                padx=20,
                pady=20
            )
            box.pack(
                side="left",
                expand=True,
                fill="both",
                padx=7
            )

            tk.Label(
                box,
                text=icon,
                bg="white",
                font=("Arial", 28)
            ).pack()

            tk.Label(
                box,
                text=name,
                bg="white",
                fg="#263b55",
                font=("Arial", 13, "bold")
            ).pack(pady=7)

        tk.Button(
            p,
            text="Find Eligible Scholarships →",
            command=lambda: self.show("Find"),
            bg="#263b55",
            fg="white",
            bd=0,
            font=("Arial", 11, "bold"),
            padx=25,
            pady=11
        ).pack(pady=35)

    def card(self, parent, title, value, fg):
        f = tk.Frame(
            parent,
            bg="white",
            bd=1,
            relief="solid",
            padx=30,
            pady=18
        )
        f.pack(
            side="left",
            expand=True,
            fill="both",
            padx=7
        )

        tk.Label(
            f,
            text=title,
            bg="white",
            fg="#69747e",
            font=("Arial", 10)
        ).pack()

        label = tk.Label(
            f,
            text=value,
            bg="white",
            fg=fg,
            font=("Arial", 21, "bold")
        )
        label.pack(pady=6)
        return label

    def update_dashboard(self):
        rows = scholarships()
        self.total.config(text=str(len(rows)))
        self.courses.config(text=str(len(COURSES)))
        self.maximum.config(
            text=f"₹{max(r[6] for r in rows):,}"
        )

    # ========================================================
    # FIND PAGE
    # ========================================================

    def find_page(self):
        p = tk.Frame(self.container, bg="#eef3f8")
        self.pages["Find"] = p

        tk.Label(
            p,
            text="Find Eligible Scholarships",
            bg="#eef3f8",
            fg="#263b55",
            font=("Arial", 23, "bold")
        ).pack(anchor="w")

        tk.Label(
            p,
            text="Enter student information to get eligible scholarships.",
            bg="#eef3f8",
            fg="#68737d",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(4, 15))

        form = tk.Frame(
            p,
            bg="white",
            bd=1,
            relief="solid",
            padx=20,
            pady=15
        )
        form.pack(fill="x")

        self.name = tk.StringVar()
        self.marks = tk.StringVar()
        self.income = tk.StringVar()
        self.caste = tk.StringVar(value="General")
        self.gender = tk.StringVar(value="Male")
        self.course = tk.StringVar(value="Engineering")

        fields = [
            ("Student Name", self.name, "entry"),
            ("Marks / Percentage", self.marks, "entry"),
            ("Annual Family Income", self.income, "entry"),
            ("Caste", self.caste, CASTES),
            ("Gender", self.gender, GENDERS),
            ("Course", self.course, COURSES)
        ]

        for i, (label, var, typ) in enumerate(fields):
            r, c = divmod(i, 2)
            c *= 2

            tk.Label(
                form,
                text=label,
                bg="white",
                fg="#263b55",
                font=("Arial", 10, "bold")
            ).grid(
                row=r,
                column=c,
                sticky="w",
                padx=10,
                pady=7
            )

            if typ == "entry":
                w = tk.Entry(
                    form,
                    textvariable=var,
                    font=("Arial", 10),
                    width=20
                )
            else:
                w = ttk.Combobox(
                    form,
                    textvariable=var,
                    values=typ,
                    state="readonly",
                    width=18
                )

            w.grid(
                row=r,
                column=c + 1,
                padx=10,
                pady=7
            )

        tk.Button(
            form,
            text="🔍 Find Scholarships",
            command=self.find,
            bg="#2563eb",
            fg="white",
            bd=0,
            font=("Arial", 10, "bold"),
            padx=18,
            pady=10
        ).grid(
            row=0,
            column=4,
            rowspan=3,
            padx=25
        )

        # ----------------------------------------------------
        # MODERN OUTPUT HEADER
        # ----------------------------------------------------

        self.output = tk.Frame(
            p,
            bg="#eef3f8"
        )
        self.output.pack(
            fill="both",
            expand=True,
            pady=(18, 0)
        )

        self.output_header = tk.Frame(
            self.output,
            bg="#263b55",
            height=75
        )
        self.output_header.pack(
            fill="x"
        )
        self.output_header.pack_propagate(False)

        self.result_title = tk.Label(
            self.output_header,
            text="🎓 Eligible Scholarships",
            bg="#263b55",
            fg="white",
            font=("Arial", 17, "bold")
        )
        self.result_title.pack(
            side="left",
            padx=20,
            pady=12
        )

        self.result_count = tk.Label(
            self.output_header,
            text="0 Eligible",
            bg="#263b55",
            fg="#dbe7f3",
            font=("Arial", 11, "bold")
        )
        self.result_count.pack(
            side="right",
            padx=20
        )

        # ----------------------------------------------------
        # OUTPUT CANVAS
        # ----------------------------------------------------

        holder = tk.Frame(
            self.output,
            bg="#eef3f8"
        )
        holder.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.canvas = tk.Canvas(
            holder,
            bg="#eef3f8",
            highlightthickness=0
        )

        scroll = ttk.Scrollbar(
            holder,
            orient="vertical",
            command=self.canvas.yview
        )

        self.canvas.configure(
            yscrollcommand=scroll.set
        )

        self.canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        scroll.pack(
            side="right",
            fill="y"
        )

        self.results_frame = tk.Frame(
            self.canvas,
            bg="#eef3f8"
        )

        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.results_frame,
            anchor="nw"
        )

        self.results_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(
                self.canvas_window,
                width=e.width
            )
        )

        self.show_empty_result()

    # ========================================================
    # EMPTY RESULT
    # ========================================================

    def show_empty_result(self):
        for w in self.results_frame.winfo_children():
            w.destroy()

        tk.Label(
            self.results_frame,
            text="🔎",
            bg="#eef3f8",
            font=("Arial", 35)
        ).pack(pady=(35, 5))

        tk.Label(
            self.results_frame,
            text="Enter student details and click",
            bg="#eef3f8",
            fg="#68737d",
            font=("Arial", 12)
        ).pack()

        tk.Label(
            self.results_frame,
            text="Find Scholarships",
            bg="#eef3f8",
            fg="#263b55",
            font=("Arial", 12, "bold")
        ).pack()

    # ========================================================
    # ELIGIBILITY
    # ========================================================

    def eligible(self, row, marks, income, caste, gender, course):
        _, name, scourse, scaste, sgender, minimum, amount, limit = row

        if scourse != course:
            return False

        if marks < minimum:
            return False

        if scaste != "All" and scaste != caste:
            return False

        if sgender != "All" and sgender != gender:
            return False

        if limit is not None and income > limit:
            return False

        return True

    # ========================================================
    # FIND SCHOLARSHIPS
    # ========================================================

    def find(self):
        student = self.name.get().strip()

        if not student:
            messagebox.showerror(
                "Input Error",
                "Please enter the student name."
            )
            return

        try:
            marks = float(self.marks.get())
            if not 0 <= marks <= 100:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Input Error",
                "Enter marks between 0 and 100."
            )
            return

        try:
            income = float(self.income.get())
            if income < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Input Error",
                "Enter a valid annual family income."
            )
            return

        caste = self.caste.get()
        gender = self.gender.get()
        course = self.course.get()

        if course not in COURSES:
            messagebox.showerror(
                "Input Error",
                "Select a valid course."
            )
            return

        result = [
            r for r in scholarships()
            if self.eligible(
                r,
                marks,
                income,
                caste,
                gender,
                course
            )
        ]

        self.display_results(
            student,
            marks,
            income,
            caste,
            gender,
            course,
            result
        )

    # ========================================================
    # MODERN RESULT CARDS
    # ========================================================

    def display_results(
        self,
        student,
        marks,
        income,
        caste,
        gender,
        course,
        result
    ):

        for w in self.results_frame.winfo_children():
            w.destroy()

        count = len(result)

        self.result_count.config(
            text=f"{count} Eligible"
        )

        self.result_title.config(
            text=f"🎓 Eligible Scholarships • {student}"
        )

        if not result:
            tk.Label(
                self.results_frame,
                text="❌ No Eligible Scholarships",
                bg="#eef3f8",
                fg="#dc2626",
                font=("Arial", 17, "bold")
            ).pack(pady=(50, 5))

            tk.Label(
                self.results_frame,
                text="No scholarship matches the entered student details.",
                bg="#eef3f8",
                fg="#68737d",
                font=("Arial", 11)
            ).pack()

            return

        for i, row in enumerate(result, 1):

            (
                sid,
                name,
                scourse,
                scaste,
                sgender,
                minimum,
                amount,
                limit
            ) = row

            card = tk.Frame(
                self.results_frame,
                bg="white",
                bd=1,
                relief="solid",
                padx=20,
                pady=14
            )
            card.pack(
                fill="x",
                pady=6
            )

            top = tk.Frame(
                card,
                bg="white"
            )
            top.pack(fill="x")

            tk.Label(
                top,
                text=f"🏆 {name}",
                bg="white",
                fg="#263b55",
                font=("Arial", 13, "bold")
            ).pack(side="left")

            tk.Label(
                top,
                text=f"₹{amount:,}",
                bg="white",
                fg="#16a34a",
                font=("Arial", 13, "bold")
            ).pack(side="right")

            details = tk.Frame(
                card,
                bg="white"
            )
            details.pack(
                fill="x",
                pady=(10, 0)
            )

            self.badge(
                details,
                f"📚 {scourse}"
            )

            self.badge(
                details,
                f"👤 {scaste}"
            )

            self.badge(
                details,
                f"⚧ {sgender}"
            )

            self.badge(
                details,
                f"📊 Minimum {minimum}%"
            )

            tk.Label(
                card,
                text=(
                    f"Student: {student}    •    "
                    f"Marks: {marks}%    •    "
                    f"Family Income: ₹{income:,.0f}"
                ),
                bg="white",
                fg="#68737d",
                font=("Arial", 9)
            ).pack(
                anchor="w",
                pady=(10, 0)
            )

            save_history(
                student,
                name,
                course,
                marks,
                income,
                caste,
                gender
            )

    # ========================================================
    # RESULT BADGE
    # ========================================================

    def badge(self, parent, text):
        tk.Label(
            parent,
            text=text,
            bg="#edf4ff",
            fg="#2563eb",
            font=("Arial", 9, "bold"),
            padx=8,
            pady=4
        ).pack(
            side="left",
            padx=(0, 7)
        )

    # ========================================================
    # DATABASE PAGE
    # ========================================================

    def database_page(self):
        p = tk.Frame(
            self.container,
            bg="#eef3f8"
        )
        self.pages["Database"] = p

        tk.Label(
            p,
            text="Scholarship Database",
            bg="#eef3f8",
            fg="#263b55",
            font=("Arial", 23, "bold")
        ).pack(anchor="w")

        tk.Label(
            p,
            text="All 25 scholarships in the system.",
            bg="#eef3f8",
            fg="#68737d",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(4, 15))

        cols = (
            "ID",
            "Scholarship",
            "Course",
            "Caste",
            "Gender",
            "Min Marks",
            "Amount"
        )

        self.db_tree = self.tree(
            p,
            cols,
            (50, 270, 140, 100, 100, 100, 120)
        )

    # ========================================================
    # TREEVIEW
    # ========================================================

    def tree(self, parent, columns, widths):
        box = tk.Frame(
            parent,
            bg="#eef3f8"
        )
        box.pack(
            fill="both",
            expand=True
        )

        tree = ttk.Treeview(
            box,
            columns=columns,
            show="headings"
        )

        for c, w in zip(columns, widths):
            tree.heading(c, text=c)
            tree.column(
                c,
                width=w,
                anchor="center"
            )

        scroll = ttk.Scrollbar(
            box,
            orient="vertical",
            command=tree.yview
        )

        tree.configure(
            yscrollcommand=scroll.set
        )

        tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scroll.pack(
            side="right",
            fill="y"
        )

        return tree

    # ========================================================
    # LOAD DATABASE
    # ========================================================

    def load_database(self):
        for item in self.db_tree.get_children():
            self.db_tree.delete(item)

        for r in scholarships():
            self.db_tree.insert(
                "",
                "end",
                values=(
                    r[0],
                    r[1],
                    r[2],
                    r[3],
                    r[4],
                    f"{r[5]}%",
                    f"₹{r[6]:,}"
                )
            )

    # ========================================================
    # HISTORY PAGE
    # ========================================================

    def history_page(self):
        p = tk.Frame(
            self.container,
            bg="#eef3f8"
        )
        self.pages["History"] = p

        tk.Label(
            p,
            text="Recommendation History",
            bg="#eef3f8",
            fg="#263b55",
            font=("Arial", 23, "bold")
        ).pack(anchor="w")

        tk.Label(
            p,
            text="Previously recommended eligible scholarships.",
            bg="#eef3f8",
            fg="#68737d",
            font=("Arial", 11)
        ).pack(anchor="w", pady=(4, 15))

        cols = (
            "Student",
            "Scholarship",
            "Course",
            "Marks",
            "Income",
            "Caste",
            "Gender",
            "Date"
        )

        self.history_tree = self.tree(
            p,
            cols,
            (130, 240, 140, 80, 120, 90, 90, 150)
        )

    # ========================================================
    # LOAD HISTORY
    # ========================================================

    def load_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)

        for r in history():
            self.history_tree.insert(
                "",
                "end",
                values=(
                    r[0],
                    r[1],
                    r[2],
                    f"{r[3]}%",
                    f"₹{r[4]:,.0f}",
                    r[5],
                    r[6],
                    r[7]
                )
            )


# ============================================================
# START
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()