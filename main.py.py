import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

# -------------------------------
# Settings
# -------------------------------
SETTINGS_FILE = "settings.json"
default_settings = {"confirm_before_delete": True}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return default_settings.copy()
    return default_settings.copy()

def save_settings(s):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(s, f)
    except:
        pass

settings = load_settings()

# -------------------------------
# Helpers
# -------------------------------
def round_to_quarter(x):
    try: x = float(x)
    except: return 0.0
    return round(x * 4) / 4.0

def clamp(x, lo, hi):
    try: x = float(x)
    except: return lo
    return max(lo, min(hi, x))

def calculate_subject_avg(exam, td, tp, use_td, use_tp):
    try: exam = float(exam) if exam != "" else 0.0
    except: exam = 0.0
    try: td = float(td) if td != "" else 0.0
    except: td = 0.0
    try: tp = float(tp) if tp != "" else 0.0
    except: tp = 0.0

    # CASE 1: Exam Only (No TD, No TP) -> 100% Exam
    if not use_td and not use_tp:
        return exam

    # CASE 2: Exam + TD + TP -> 60% Exam, 20% TD, 20% TP
    if use_td and use_tp:
        return exam*0.6 + td*0.2 + tp*0.2

    # CASE 3: Exam + TD -> 60% Exam, 40% TD
    if use_td:
        return exam*0.6 + td*0.4

    # CASE 4: Exam + TP -> 60% Exam, 40% TP
    if use_tp:
        return exam*0.6 + tp*0.4

    return exam

# -------------------------------
# UI
# -------------------------------
root = tk.Tk()
root.title("University GPA Calculator (Algeria)")
root.geometry("1200x640")
root.minsize(1000, 520)

style = ttk.Style()
style.theme_use("clam")

outer = ttk.Frame(root, padding=8)
outer.pack(fill="both", expand=True)

frame = ttk.Frame(outer)
frame.grid(row=0, column=0, sticky="nsew")
outer.rowconfigure(0, weight=1)
outer.columnconfigure(0, weight=1)

columns = ["Delete","Subject","Exam","TD","TP","TD_Check","TP_Check","Coef","Final"]
tree = ttk.Treeview(frame, columns=columns, show="headings", height=14)

for col in columns:
    tree.heading(col, text=col)

tree.column("Delete", width=50, anchor="center", stretch=False)
tree.column("Subject", width=300, anchor="w", stretch=True)
tree.column("Exam", width=120, anchor="center", stretch=True)
tree.column("TD", width=120, anchor="center", stretch=True)
tree.column("TP", width=120, anchor="center", stretch=True)
tree.column("TD_Check", width=70, anchor="center", stretch=False)
tree.column("TP_Check", width=70, anchor="center", stretch=False)
tree.column("Coef", width=90, anchor="center", stretch=False)
tree.column("Final", width=100, anchor="center", stretch=False)

vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
tree.configure(yscroll=vsb.set, xscroll=hsb.set)

tree.grid(row=0, column=0, sticky="nsew")
vsb.grid(row=0, column=1, sticky="ns")
hsb.grid(row=1, column=0, sticky="ew")
frame.rowconfigure(0, weight=1)
frame.columnconfigure(0, weight=1)

tree.tag_configure("even", background="#ffffff")
tree.tag_configure("odd", background="#f7fbff")

def insert_row(values, idx=None):
    children = tree.get_children()
    pos = idx if idx is not None else len(children)
    tag = "even" if pos % 2 == 0 else "odd"
    return tree.insert("", "end", values=values, tags=(tag,))

# -----------------------------------
# Default subjects
# -----------------------------------
default_subjects = [
    ("Physics", True, True),
    ("Chemistry", True, True),
    ("Algebra", True, False),
    ("Ethics (Exam Only)", False, False), # Added example
    ("C.Science", False, True)
]

def add_default_subjects():
    for sub, td, tp in default_subjects:
        td_val = "0/20" if td else ""
        tp_val = "0/20" if tp else ""
        td_check = "✔" if td else ""
        tp_check = "✔" if tp else ""
        insert_row(["✖", sub, "0/20", td_val, tp_val, td_check, tp_check, "1", "0.00"])

add_default_subjects()

# -----------------------------------
# Add Row Button
# -----------------------------------
ADD_ROW_ID = None
def insert_add_button_row():
    global ADD_ROW_ID
    ADD_ROW_ID = insert_row(["+", "Add new subject", "", "", "", "", "", "", ""], None)

insert_add_button_row()

def add_subject():
    tree.delete(ADD_ROW_ID)
    insert_row(["✖","New Subject","0/20","","","","","1","0.00"])
    insert_add_button_row()

# -----------------------------------
# Update final
# -----------------------------------
def update_final(item):
    if item == ADD_ROW_ID: 
        return

    vals = tree.item(item, "values")

    exam_s = vals[2].replace("/20", "") if vals[2] else "0"
    td_s   = vals[3].replace("/20", "") if vals[3] else ""
    tp_s   = vals[4].replace("/20", "") if vals[4] else ""

    use_td = (vals[5] == "✔")
    use_tp = (vals[6] == "✔")

    try: coef = float(vals[7])
    except: coef = 1.0

    exam = float(exam_s) if exam_s else 0.0
    td = float(td_s) if td_s else 0.0
    tp = float(tp_s) if tp_s else 0.0

    avg = calculate_subject_avg(exam, td, tp, use_td, use_tp)
    avg = round(avg, 2)

    new_vals = list(vals)
    new_vals[8] = f"{avg:.2f}"
    tree.item(item, values=new_vals)

def update_all():
    for iid in tree.get_children():
        update_final(iid)

# -----------------------------------
# Delete popup
# -----------------------------------
def show_delete_popup(row):
    popup = tk.Toplevel(root)
    popup.transient(root)
    popup.title("Confirm Delete")
    popup.resizable(False, False)
    popup.grab_set()

    frm = ttk.Frame(popup, padding=12)
    frm.pack(fill="both", expand=True)

    ttk.Label(frm, text="Do you want to delete this subject?", font=("Segoe UI", 11, "bold")).pack(pady=(4,8))
    dont_var = tk.BooleanVar(value=False)
    ttk.Checkbutton(frm, text="Don't ask me again", variable=dont_var).pack(pady=(0,8))

    btns = ttk.Frame(frm)
    btns.pack(pady=(6,0))

    def yes():
        if dont_var.get():
            settings["confirm_before_delete"] = False
            save_settings(settings)
        try: tree.delete(row)
        except: pass
        popup.destroy()

    ttk.Button(btns, text="Yes", command=yes).pack(side="left", padx=8)
    ttk.Button(btns, text="No", command=popup.destroy).pack(side="left", padx=8)

# -----------------------------------
# Click actions
# -----------------------------------
def on_single_click(event):
    row = tree.identify_row(event.y)
    col = tree.identify_column(event.x)

    if not row or not col:
        return

    col_index = int(col.replace("#", "")) - 1
    col_name = columns[col_index]

    if row == ADD_ROW_ID:
        add_subject()
        return

    if col_name == "Delete":
        if settings.get("confirm_before_delete", True):
            show_delete_popup(row)
        else:
            tree.delete(row)
        return

    if col_name == "TD_Check":
        vals = list(tree.item(row, "values"))
        if vals[5] == "✔":
            vals[5] = ""
            vals[3] = ""
        else:
            vals[5] = "✔"
            vals[3] = "0/20"
        tree.item(row, values=vals)
        update_final(row)
        return

    if col_name == "TP_Check":
        vals = list(tree.item(row, "values"))
        if vals[6] == "✔":
            vals[6] = ""
            vals[4] = ""
        else:
            vals[6] = "✔"
            vals[4] = "0/20"
        tree.item(row, values=vals)
        update_final(row)
        return

# -----------------------------------
# Edit cells
# -----------------------------------
def edit_cell(event):
    item = tree.identify_row(event.y)
    column = tree.identify_column(event.x)

    if not item or item == ADD_ROW_ID:
        return

    col_index = int(column.replace("#", "")) - 1
    col_name = columns[col_index]

    if col_name not in ("Subject", "Exam", "TD", "TP", "Coef"):
        return

    vals = tree.item(item, "values")
    if col_name == "TD" and vals[5] != "✔":
        return
    if col_name == "TP" and vals[6] != "✔":
        return

    try:
        x, y, width, height = tree.bbox(item, column)
    except:
        return

    current = tree.set(item, col_name).replace("/20","") if col_name in ("Exam","TD","TP") else tree.set(item, col_name)

    entry = tk.Entry(tree)
    entry.place(x=x, y=y, width=width, height=height)
    entry.insert(0, current)
    entry.focus()

    def save_edit(e=None):
        new = entry.get().strip()

        if not new.replace(".", "", 1).isdigit() and col_name != "Subject":
            new = ""

        if col_name in ("Exam","TD","TP"):
            val = float(new) if new else 0.0
            val = clamp(val,0.0,20.0)
            val = round_to_quarter(val)
            display = f"{int(val)}/20" if val.is_integer() else f"{val:.2f}/20"
            tree.set(item, col_name, display)
            update_final(item)

        elif col_name == "Coef":
            c = float(new) if new else 1.0
            c = max(0.0, c)
            tree.set(item, col_name, str(int(c)) if c.is_integer() else f"{c:.2f}")
            update_final(item)

        else:
            tree.set(item, col_name, new if new else "Unnamed")

        entry.destroy()

    entry.bind("<Return>", save_edit)
    entry.bind("<FocusOut>", save_edit)

# -----------------------------------
# GPA Calculation (FIXED)
# -----------------------------------
def calculate_semester_gpa():
    children = [c for c in tree.get_children() if c != ADD_ROW_ID]

    if not children:
        messagebox.showinfo("Semester GPA", "No subjects to calculate.")
        return

    total_weighted = 0.0
    total_coef = 0.0

    for iid in children:
        vals = tree.item(iid, "values")
        
        try: final = float(vals[8])
        except: final = 0.0

        try: coef = float(vals[7])
        except: coef = 1.0

        # We now simply add everything. 
        # The logic in calculate_subject_avg() already handles cases 
        # where TD/TP are missing (it just uses 100% Exam).
        total_weighted += final * coef
        total_coef += coef

    if total_coef == 0:
        messagebox.showwarning("Semester GPA", "No subjects included in calculation.")
        return

    gpa = round(total_weighted / total_coef, 2)
    messagebox.showinfo("Semester GPA", f"GPA: {gpa:.2f}")

# -----------------------------------
# RESET BUTTON
# -----------------------------------
def reset_all():
    for iid in tree.get_children():
        if iid == ADD_ROW_ID:
            continue
        vals = list(tree.item(iid, "values"))
        vals[2] = "0/20"
        vals[3] = "0/20" if vals[5] == "✔" else ""
        vals[4] = "0/20" if vals[6] == "✔" else ""
        tree.item(iid, values=vals)
    update_all()

# -----------------------------------
# Bindings
# -----------------------------------
tree.bind("<Button-1>", on_single_click)
tree.bind("<Double-1>", edit_cell)

# -----------------------------------
# Buttons
# -----------------------------------
buttons_frame = ttk.Frame(outer, padding=(0,8,0,0))
buttons_frame.grid(row=1, column=0, sticky="ew")

ttk.Button(buttons_frame, text="Calculate GPA", command=calculate_semester_gpa).pack(side="left")
ttk.Button(buttons_frame, text="Recompute", command=update_all).pack(side="left", padx=8)
ttk.Button(buttons_frame, text="Reset", command=reset_all).pack(side="left", padx=8)

# -----------------------------------
# Main loop
# -----------------------------------
root.mainloop()
