import sqlite3
import os
import tkinter as tk
from tkinter import ttk, messagebox

DB_NAME = "academic_records.db"
SCHEMA_FILE = os.path.join(os.path.dirname(__file__), "schema.sql")


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")
    if os.path.exists(SCHEMA_FILE):
        with open(SCHEMA_FILE, "r") as f:
            cursor.executescript(f.read())
    conn.commit()
    conn.close()


class AcademicDBApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Academic Record Management System")
        self.geometry("750x500")

        init_db()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.tab_dept = ttk.Frame(self.notebook)
        self.tab_student = ttk.Frame(self.notebook)
        self.tab_reports = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_dept, text="Add Department")
        self.notebook.add(self.tab_student, text="Add Student")
        self.notebook.add(self.tab_reports, text="Reports")

        self.build_dept_tab()
        self.build_student_tab()
        self.build_reports_tab()

    def build_dept_tab(self):
        ttk.Label(self.tab_dept, text="Department Name:").grid(row=0, column=0, pady=5, padx=5)
        self.ent_dept_name = ttk.Entry(self.tab_dept, width=30)
        self.ent_dept_name.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(self.tab_dept, text="Building Location:").grid(row=1, column=0, pady=5, padx=5)
        self.ent_dept_bldg = ttk.Entry(self.tab_dept, width=30)
        self.ent_dept_bldg.grid(row=1, column=1, pady=5, padx=5)

        ttk.Button(self.tab_dept, text="Insert Department", command=self.add_department).grid(row=2, column=0, columnspan=2, pady=10)

    def add_department(self):
        name = self.ent_dept_name.get().strip()
        bldg = self.ent_dept_bldg.get().strip()

        if not name or not bldg:
            messagebox.showwarning("Error", "Fill in all fields.")
            return

        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT INTO departments (department_name, building) VALUES (?, ?);", (name, bldg))
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Department added.")
            self.ent_dept_name.delete(0, tk.END)
            self.ent_dept_bldg.delete(0, tk.END)
            self.refresh_department_dropdown()
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Department name already exists.")

    def build_student_tab(self):
        ttk.Label(self.tab_student, text="First Name:").grid(row=0, column=0, pady=5, padx=5)
        self.ent_fname = ttk.Entry(self.tab_student, width=30)
        self.ent_fname.grid(row=0, column=1, pady=5, padx=5)

        ttk.Label(self.tab_student, text="Last Name:").grid(row=1, column=0, pady=5, padx=5)
        self.ent_lname = ttk.Entry(self.tab_student, width=30)
        self.ent_lname.grid(row=1, column=1, pady=5, padx=5)

        ttk.Label(self.tab_student, text="Email:").grid(row=2, column=0, pady=5, padx=5)
        self.ent_email = ttk.Entry(self.tab_student, width=30)
        self.ent_email.grid(row=2, column=1, pady=5, padx=5)

        ttk.Label(self.tab_student, text="GPA:").grid(row=3, column=0, pady=5, padx=5)
        self.ent_gpa = ttk.Entry(self.tab_student, width=30)
        self.ent_gpa.grid(row=3, column=1, pady=5, padx=5)

        ttk.Label(self.tab_student, text="Department:").grid(row=4, column=0, pady=5, padx=5)
        self.cbo_dept = ttk.Combobox(self.tab_student, width=28, state="readonly")
        self.cbo_dept.grid(row=4, column=1, pady=5, padx=5)

        ttk.Button(self.tab_student, text="Register Student", command=self.add_student).grid(row=5, column=0, columnspan=2, pady=10)

        self.refresh_department_dropdown()

    def refresh_department_dropdown(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT department_name FROM departments ORDER BY department_name;")
        depts = [row[0] for row in cursor.fetchall()]
        conn.close()
        self.cbo_dept["values"] = depts

    def add_student(self):
        fname = self.ent_fname.get().strip()
        lname = self.ent_lname.get().strip()
        email = self.ent_email.get().strip()
        gpa_str = self.ent_gpa.get().strip()
        dept_name = self.cbo_dept.get()

        if not all([fname, lname, email, gpa_str, dept_name]):
            messagebox.showwarning("Error", "All fields are required.")
            return

        try:
            gpa = float(gpa_str)
            if not (0.0 <= gpa <= 4.0):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "GPA must be between 0.0 and 4.0.")
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT department_id FROM departments WHERE department_name = ?;", (dept_name,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            return

        dept_id = row[0]

        try:
            cursor.execute(
                "INSERT INTO students (first_name, last_name, email, gpa, department_id) VALUES (?, ?, ?, ?, ?);",
                (fname, lname, email, gpa, dept_id)
            )
            conn.commit()
            conn.close()

            messagebox.showinfo("Success", "Student registered.")
            self.ent_fname.delete(0, tk.END)
            self.ent_lname.delete(0, tk.END)
            self.ent_email.delete(0, tk.END)
            self.ent_gpa.delete(0, tk.END)
            self.cbo_dept.set("")
        except sqlite3.IntegrityError:
            messagebox.showerror("Error", "Email must be unique.")

    def build_reports_tab(self):
        btn_frame = ttk.Frame(self.tab_reports)
        btn_frame.pack(fill="x", pady=5)

        ttk.Button(btn_frame, text="Honor Roll Students", command=self.run_filter_query).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Department Roster", command=self.run_join_query).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Department Summary", command=self.run_aggregate_query).pack(side="left", padx=5)

        self.tree = ttk.Treeview(self.tab_reports, show="headings")
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)

    def display_in_tree(self, columns, rows):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = columns
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center")
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def run_filter_query(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT student_id, first_name || ' ' || last_name, email, gpa FROM students WHERE gpa >= 3.50 ORDER BY gpa DESC;")
        rows = cursor.fetchall()
        conn.close()
        self.display_in_tree(["ID", "Name", "Email", "GPA"], rows)

    def run_join_query(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT s.student_id, s.first_name || ' ' || s.last_name, d.department_name, d.building FROM students s INNER JOIN departments d ON s.department_id = d.department_id ORDER BY d.department_name;")
        rows = cursor.fetchall()
        conn.close()
        self.display_in_tree(["ID", "Student Name", "Department", "Building"], rows)

    def run_aggregate_query(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT d.department_name, COUNT(s.student_id), ROUND(AVG(s.gpa), 2) FROM departments d LEFT JOIN students s ON d.department_id = s.department_id GROUP BY d.department_id;")
        rows = cursor.fetchall()
        conn.close()
        self.display_in_tree(["Department", "Total Students", "Average GPA"], rows)


if __name__ == "__main__":
    app = AcademicDBApp()
    app.mainloop()