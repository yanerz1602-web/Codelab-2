import os
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, messagebox

COURSEWORK_MAX = 60        
EXAM_MAX = 100
TOTAL_MAX = 160            

SIDEBAR = "#3f4651"       
BUTTON = "#d9dde3"        
BUTTON_HOVER = "#eceef2"
PAGE = "#f3f4f6"          
HEADER = "#e5e7eb"        
STRIPE = "#f9fafb"         
SELECTED = "#d1d5db"
TEXT = "#1f2937"
MUTED = "#6b7280"


def findDataFile():
    here = os.path.dirname(os.path.abspath(__file__))
    for path in (os.path.join(here, "studentMarks.txt"),
                 os.path.join(here, "resources", "studentMarks.txt")):
        if os.path.exists(path):
            return path
    return os.path.join(here, "studentMarks.txt")


def loadStudents(path):
    loaded = []
    if not os.path.exists(path):
        return loaded
    with open(path, encoding="utf-8-sig") as file:
        lines = [line.strip() for line in file if line.strip()]
    for line in lines[1:]:                     
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 6:
            continue
        try:
            loaded.append({"code": int(parts[0]), "name": parts[1],
                           "c1": int(parts[2]), "c2": int(parts[3]),
                           "c3": int(parts[4]), "exam": int(parts[5])})
        except ValueError:
            continue
    return loaded


def saveStudents(path, student_list):
    try:
        with open(path, "w", encoding="utf-8") as file:
            file.write(f"{len(student_list)}\n")
            for s in student_list:
                file.write(f"{s['code']},{s['name']},{s['c1']},{s['c2']},"
                           f"{s['c3']},{s['exam']}\n")
        return True
    except OSError as error:
        messagebox.showerror("Couldn't save", f"The file could not be saved:\n{error}")
        return False


def courseworkTotal(s):
    return s["c1"] + s["c2"] + s["c3"]


def totalMark(s):
    return courseworkTotal(s) + s["exam"]


def percentage(s):
    return totalMark(s) / TOTAL_MAX * 100


def getGrade(pct):
    if pct >= 70:
        return "A"
    if pct >= 60:
        return "B"
    if pct >= 50:
        return "C"
    if pct >= 40:
        return "D"
    return "F"


DATA_FILE = findDataFile()
students = loadStudents(DATA_FILE)

root = tk.Tk()
root.title("Student Manager")
root.geometry("980x560")
root.minsize(900, 500)
root.configure(bg=PAGE)

_available = set(tkfont.families())
FONT = next((f for f in ("Segoe UI", "Helvetica Neue", "Helvetica", "Arial")
             if f in _available), "Arial")

style = ttk.Style()
style.theme_use("clam")

for name, anchor, padding in (("Menu.TButton", "w", (14, 9)), ("TButton", "center", (10, 6))):
    style.configure(name, background=BUTTON, foreground=TEXT, anchor=anchor,
                    padding=padding, borderwidth=0, relief="flat", font=(FONT, 10),
                    bordercolor=BUTTON, lightcolor=BUTTON, darkcolor=BUTTON)
    style.map(name, background=[("active", BUTTON_HOVER)],
              bordercolor=[("active", BUTTON_HOVER)],
              lightcolor=[("active", BUTTON_HOVER)],
              darkcolor=[("active", BUTTON_HOVER)])

# pop-up widgets
style.configure("TFrame", background=PAGE)
style.configure("TLabel", background=PAGE, foreground=TEXT, font=(FONT, 10))
style.configure("TRadiobutton", background=PAGE, foreground=TEXT, font=(FONT, 10))
style.map("TRadiobutton", background=[("active", PAGE)])
style.configure("TEntry", fieldbackground="white", foreground=TEXT, padding=4)

# table
style.configure("Treeview", rowheight=32, font=(FONT, 10), background="white",
                fieldbackground="white", foreground=TEXT, borderwidth=0)
style.configure("Treeview.Heading", font=(FONT, 10, "bold"), background=HEADER,
                foreground=TEXT, relief="flat", padding=8)
style.map("Treeview.Heading", background=[("active", SELECTED)])
style.map("Treeview", background=[("selected", SELECTED)],
          foreground=[("selected", TEXT)])
style.configure("Vertical.TScrollbar", background=SELECTED, troughcolor=STRIPE,
                borderwidth=0, arrowcolor=MUTED)


def showRecords(title, records, summary=""):
    heading_label.config(text=title)
    tree.delete(*tree.get_children())
    for index, s in enumerate(records):
        pct = percentage(s)
        tree.insert("", "end", tags=("odd" if index % 2 else "even",), values=(
            s["name"], s["code"], f"{courseworkTotal(s)} / {COURSEWORK_MAX}",
            f"{s['exam']} / {EXAM_MAX}", f"{pct:.1f}%", getGrade(pct)))
    summary_label.config(text=summary)


def noData():
    messagebox.showinfo("No records", "There are no student records yet.\n"
                                      "Use option 6 to add one.")


def makeDialog(title):
    window = tk.Toplevel(root)
    window.title(title)
    window.configure(bg=PAGE)
    window.resizable(False, False)
    window.geometry(f"+{root.winfo_x() + 250}+{root.winfo_y() + 90}")
    window.transient(root)
    body = ttk.Frame(window, padding=20)
    body.pack(fill="both", expand=True)
    try:
        window.wait_visibility()
        window.grab_set()
    except tk.TclError:
        pass
    return window, body


def pickStudent(prompt):
    window, body = makeDialog("Select a student")
    result = {"student": None}
    shown = []
    search_var = tk.StringVar()

    ttk.Label(body, text=prompt, font=(FONT, 11, "bold")).pack(anchor="w")
    ttk.Label(body, text="Search by name or student number:").pack(anchor="w", pady=(10, 3))
    entry = ttk.Entry(body, textvariable=search_var, width=38)
    entry.pack(fill="x")
    listbox = tk.Listbox(body, height=9, font=(FONT, 10), exportselection=False,
                         activestyle="none", bd=0, bg="white", fg=TEXT,
                         selectbackground=SIDEBAR, selectforeground="white",
                         highlightthickness=1, highlightbackground=SELECTED,
                         highlightcolor=SELECTED)
    listbox.pack(fill="x", pady=10)

    def refresh(*args):
        term = search_var.get().strip().lower()
        shown.clear()
        listbox.delete(0, tk.END)
        for s in sorted(students, key=lambda st: st["name"].lower()):
            label = f"{s['code']}   {s['name']}"
            if term in label.lower():
                shown.append(s)
                listbox.insert(tk.END, label)
        if shown:
            listbox.selection_set(0)

    def choose(event=None):
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("Nobody selected", "Please pick a student.",
                                   parent=window)
            return
        result["student"] = shown[selection[0]]
        window.destroy()

    search_var.trace_add("write", refresh)
    entry.bind("<Return>", choose)
    listbox.bind("<Double-Button-1>", choose)

    buttons = ttk.Frame(body)
    buttons.pack(fill="x")
    ttk.Button(buttons, text="Select", command=choose).pack(side="right")
    ttk.Button(buttons, text="Cancel", command=window.destroy).pack(side="right", padx=6)

    refresh()
    entry.focus()
    window.wait_window()
    return result["student"]


def validateStudent(values, original=None):
    try:
        code = int(values["code"])
    except ValueError:
        return None, "Student number must be a whole number."
    if not 1000 <= code <= 9999:
        return None, "Student number must be between 1000 and 9999."
    for other in students:
        if other is not original and other["code"] == code:
            return None, f"Student number {code} already belongs to {other['name']}."

    name = values["name"].strip()
    if not name:
        return None, "Please enter the student's name."
    if "," in name:
        return None, "The name can't contain a comma."

    record = {"code": code, "name": name}
    for key, label, maximum in (("c1", "Coursework 1", 20), ("c2", "Coursework 2", 20),
                                ("c3", "Coursework 3", 20), ("exam", "Exam mark", EXAM_MAX)):
        try:
            mark = int(values[key])
        except ValueError:
            return None, f"{label} must be a whole number."
        if not 0 <= mark <= maximum:
            return None, f"{label} must be between 0 and {maximum}."
        record[key] = mark
    return record, None


def studentForm(title, student=None):
    window, body = makeDialog(title)
    result = {"record": None}

    fields = [("Student number (1000-9999)", "code"), ("Full name", "name"),
              ("Coursework 1 (0-20)", "c1"), ("Coursework 2 (0-20)", "c2"),
              ("Coursework 3 (0-20)", "c3"), ("Exam mark (0-100)", "exam")]

    ttk.Label(body, text=title, font=(FONT, 13, "bold")).grid(
        row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

    entries = {}
    for row, (label, key) in enumerate(fields, start=1):
        ttk.Label(body, text=label).grid(row=row, column=0, sticky="w", pady=5)
        entry = ttk.Entry(body, width=20)
        entry.grid(row=row, column=1, padx=(14, 0), pady=5)
        if student:
            entry.insert(0, str(student[key]))
        entries[key] = entry

    def save(event=None):
        values = {key: entry.get() for key, entry in entries.items()}
        record, error = validateStudent(values, student)
        if error:
            messagebox.showerror("Please check the form", error, parent=window)
            return
        result["record"] = record
        window.destroy()

    for entry in entries.values():
        entry.bind("<Return>", save)

    buttons = ttk.Frame(body)
    buttons.grid(row=len(fields) + 1, column=0, columnspan=2, sticky="e", pady=(14, 0))
    ttk.Button(buttons, text="Cancel", command=window.destroy).pack(side="left", padx=6)
    ttk.Button(buttons, text="Save", command=save).pack(side="left")

    entries["code"].focus()
    window.wait_window()
    return result["record"]


def askSortOptions():
    window, body = makeDialog("Sort records")
    result = {"choice": None}
    key_var = tk.StringVar(value="name")
    order_var = tk.StringVar(value="asc")

    ttk.Label(body, text="Sort by", font=(FONT, 11, "bold")).pack(anchor="w")
    for text, value in (("Name", "name"), ("Student number", "code"),
                        ("Overall percentage", "percentage")):
        ttk.Radiobutton(body, text=text, variable=key_var, value=value).pack(anchor="w", pady=2)

    ttk.Label(body, text="Order", font=(FONT, 11, "bold")).pack(anchor="w", pady=(12, 0))
    for text, value in (("Ascending", "asc"), ("Descending", "desc")):
        ttk.Radiobutton(body, text=text, variable=order_var, value=value).pack(anchor="w", pady=2)

    def ok():
        result["choice"] = (key_var.get(), order_var.get() == "desc")
        window.destroy()

    buttons = ttk.Frame(body)
    buttons.pack(fill="x", pady=(16, 0))
    ttk.Button(buttons, text="Sort", command=ok).pack(side="right")
    ttk.Button(buttons, text="Cancel", command=window.destroy).pack(side="right", padx=6)

    window.wait_window()
    return result["choice"]


def displayAll(title):
    if not students:
        showRecords(title, [], "No student records to show.")
        return
    average = sum(percentage(s) for s in students) / len(students)
    showRecords(title, students,
                f"Students in class: {len(students)}      Average mark: {average:.1f}%")


def viewAllRecords():
    displayAll("All student records")


def viewIndividual():
    if not students:
        noData()
        return
    student = pickStudent("Which student would you like to view?")
    if student:
        showRecords("Individual student record", [student])


def showHighest():
    if not students:
        noData()
        return
    best = max(totalMark(s) for s in students)
    showRecords("Highest overall mark", [s for s in students if totalMark(s) == best],
                f"Total mark: {best} / {TOTAL_MAX}")


def showLowest():
    if not students:
        noData()
        return
    worst = min(totalMark(s) for s in students)
    showRecords("Lowest overall mark", [s for s in students if totalMark(s) == worst],
                f"Total mark: {worst} / {TOTAL_MAX}")


def sortRecords():
    if not students:
        noData()
        return
    choice = askSortOptions()
    if choice is None:
        return
    key, descending = choice
    if key == "name":
        key_function, label = (lambda s: s["name"].lower()), "name"
    elif key == "code":
        key_function, label = (lambda s: s["code"]), "student number"
    else:
        key_function, label = percentage, "overall percentage"
    direction = "descending" if descending else "ascending"
    showRecords(f"Sorted by {label} ({direction})",
                sorted(students, key=key_function, reverse=descending))


def addStudent():
    record = studentForm("Add a student")
    if record is None:
        return
    students.append(record)
    if saveStudents(DATA_FILE, students):
        displayAll(f"{record['name']} added")


def deleteStudent():
    if not students:
        noData()
        return
    student = pickStudent("Which student would you like to delete?")
    if student is None:
        return
    if not messagebox.askyesno("Delete student",
                               f"Delete {student['name']} ({student['code']})?\n\n"
                               "This can't be undone.", icon="warning"):
        return
    students.remove(student)
    if saveStudents(DATA_FILE, students):
        displayAll(f"{student['name']} deleted")


def updateStudent():
    if not students:
        noData()
        return
    student = pickStudent("Which student would you like to update?")
    if student is None:
        return
    record = studentForm("Update student record", student)
    if record is None:
        return
    student.update(record)
    if saveStudents(DATA_FILE, students):
        showRecords("Record updated", [student])


sidebar = tk.Frame(root, bg=SIDEBAR, width=290)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(sidebar, text="Student Manager", font=(FONT, 16, "bold"),
         bg=SIDEBAR, fg="white").pack(anchor="w", padx=18, pady=(24, 18))

menu = [
    ("1.  View all student records", viewAllRecords),
    ("2.  View individual student record", viewIndividual),
    ("3.  Show student with highest total score", showHighest),
    ("4.  Show student with lowest total score", showLowest),
    None,
    ("5.  Sort student records", sortRecords),
    ("6.  Add a student record", addStudent),
    ("7.  Delete a student record", deleteStudent),
    ("8.  Update a student's record", updateStudent),
]
for item in menu:
    if item is None:
        tk.Frame(sidebar, bg=SIDEBAR, height=16).pack()
        continue
    text, command = item
    ttk.Button(sidebar, text=text, command=command, style="Menu.TButton").pack(
        fill="x", padx=16, pady=3)

ttk.Button(sidebar, text="Quit", command=root.destroy, style="Menu.TButton").pack(
    side="bottom", fill="x", padx=16, pady=18)

main = tk.Frame(root, bg=PAGE, padx=26, pady=22)
main.pack(side="left", fill="both", expand=True)

heading_label = tk.Label(main, text="", font=(FONT, 17, "bold"), bg=PAGE, fg=TEXT,
                         anchor="w")
heading_label.pack(fill="x", pady=(0, 12))

table_frame = tk.Frame(main, bg=SELECTED, padx=1, pady=1)
table_frame.pack(fill="both", expand=True)

columns = ("name", "code", "coursework", "exam", "overall", "grade")
headings = ("Name", "Student No.", "Coursework", "Exam", "Overall %", "Grade")
widths = (200, 100, 110, 90, 90, 60)

tree = ttk.Treeview(table_frame, columns=columns, show="headings")
for column, heading, width in zip(columns, headings, widths):
    align = "w" if column == "name" else "center"
    tree.heading(column, text=heading, anchor=align)
    tree.column(column, width=width, anchor=align, stretch=(column == "name"))
tree.tag_configure("even", background="white")
tree.tag_configure("odd", background=STRIPE)

scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
tree.pack(side="left", fill="both", expand=True)
scrollbar.pack(side="right", fill="y")

summary_label = tk.Label(main, text="", font=(FONT, 11, "bold"), bg=PAGE, fg=TEXT,
                         anchor="w")
summary_label.pack(fill="x", pady=(12, 0))

showRecords("Welcome - choose an option from the menu", [],
            f"Loaded {len(students)} students from {os.path.basename(DATA_FILE)}")

if not os.path.exists(DATA_FILE):
    messagebox.showwarning("File not found",
                           "studentMarks.txt wasn't found, so you're starting with an "
                           "empty class.\nAdding a student will create the file.")

root.mainloop()
