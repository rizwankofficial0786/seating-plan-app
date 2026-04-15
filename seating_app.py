import pdfplumber
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox
import re

COLLEGE_NAME = "Bundelkhand University"
EXAM_NAME = "Seating Plan"
STUDENTS_PER_ROOM = 50


# -------- EXTRACT STUDENTS --------
def extract_students(pdf_path):
    students = []

    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()

                if not text:
                    continue

                lines = text.split("\n")

                for line in lines:
                    try:
                        if "Name" in line or "Roll" in line:
                            continue

                        roll_match = re.search(r"\b\d{12,14}\b", line)
                        if not roll_match:
                            continue

                        roll = roll_match.group()

                        name_part = line[:roll_match.start()]
                        name_part = re.sub(r"^\d+\s*", "", name_part)
                        name_part = re.sub(r"BU\d+", "", name_part)

                        name = name_part.strip()

                        if len(name) < 3:
                            continue

                        students.append([name, roll])

                    except:
                        continue

    except Exception as e:
        messagebox.showerror("PDF Error", str(e))
        return []

    return students


# -------- SEATING --------
def assign_seating(df):
    rows = []
    seats = []
    rooms = []

    for i in range(len(df)):
        room = (i // 50) + 1
        pos = i % 50

        if pos < 25:
            row = "Row-1"
            seat = pos + 1
        else:
            row = "Row-2"
            seat = (pos - 25) + 1

        rooms.append(room)
        rows.append(row)
        seats.append(seat)

    df["Room"] = rooms
    df["Row"] = rows
    df["Seat No"] = seats

    return df


# -------- MAIN FUNCTION --------
def generate_seating():
    file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])

    if not file_path:
        return

    students = extract_students(file_path)

    if not students:
        messagebox.showerror("Error", "❌ PDF read nahi ho rahi ya galat format hai")
        return

    df = pd.DataFrame(students, columns=["Name", "Roll No"])

    df = df.reset_index(drop=True)
    df = assign_seating(df)

    df.to_excel("Seating_Plan.xlsx", index=False)

    messagebox.showinfo("Success", "✅ Seating Plan Ready!\nFile: Seating_Plan.xlsx")


# -------- GUI --------
root = tk.Tk()
root.title("Seating Plan Generator")
root.geometry("400x220")

tk.Label(root, text=COLLEGE_NAME, font=("Arial", 14, "bold")).pack(pady=5)
tk.Label(root, text=EXAM_NAME).pack()

tk.Button(root, text="Upload PDF & Generate", command=generate_seating, height=2).pack(pady=40)

root.mainloop()