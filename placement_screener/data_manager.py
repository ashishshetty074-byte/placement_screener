"""
data_manager.py
----------------
Handles all I/O: reading student CSVs into Student objects, generating a
sample dataset, and exporting screening results to CSV.

Kept separate from models.py and engine.py so file-format details (column
names, encoding, pandas quirks) never leak into the business logic.
"""

from __future__ import annotations

import io
from typing import Optional

import pandas as pd

from models import Branch, EligibilityResult, Student

STUDENT_COLUMNS = [
    "roll_no",
    "name",
    "branch",
    "cgpa",
    "active_backlogs",
    "tenth_percent",
    "twelfth_percent",
    "gender",
    "skills",
]


def _to_branch(value: str) -> Branch:
    value = str(value).strip().upper()
    for b in Branch:
        if b.value.upper() == value or b.name == value:
            return b
    return Branch.OTHER


def dataframe_to_students(df: pd.DataFrame) -> list[Student]:
    """Convert an uploaded CSV DataFrame into a list of validated Student objects.

    Rows with unparseable numeric fields are skipped rather than crashing the
    whole upload -- a real placement cell's spreadsheet will always have a
    few messy rows.
    """
    students: list[Student] = []
    for _, row in df.iterrows():
        try:
            skills_raw = str(row.get("skills", "") or "")
            skills = tuple(s.strip() for s in skills_raw.split(",") if s.strip())
            students.append(
                Student(
                    roll_no=str(row["roll_no"]).strip(),
                    name=str(row["name"]).strip(),
                    branch=_to_branch(row["branch"]),
                    cgpa=float(row["cgpa"]),
                    active_backlogs=int(row["active_backlogs"]),
                    tenth_percent=float(row["tenth_percent"]),
                    twelfth_percent=float(row["twelfth_percent"]),
                    gender=str(row.get("gender", "Not specified") or "Not specified").strip(),
                    skills=skills,
                )
            )
        except (KeyError, ValueError, TypeError):
            # Skip malformed row; caller can surface a warning with the count.
            continue
    return students


def load_students_csv(file_like) -> tuple[list[Student], int]:
    """Returns (students, skipped_row_count)."""
    df = pd.read_csv(file_like)
    total = len(df)
    students = dataframe_to_students(df)
    return students, total - len(students)


def sample_dataframe() -> pd.DataFrame:
    """A small realistic sample dataset for demoing the screener."""
    rows = [
        ("CS101", "Ananya Rao", "CSE", 8.7, 0, 92.0, 89.5, "Female", "Python,SQL"),
        ("CS102", "Rahul Verma", "CSE", 6.2, 2, 78.0, 74.0, "Male", "Java"),
        ("IT201", "Sneha Iyer", "IT", 7.9, 0, 85.0, 88.0, "Female", "Python,React"),
        ("EC301", "Karthik M", "ECE", 7.1, 1, 80.0, 76.0, "Male", "C,Embedded"),
        ("CS103", "Divya Sharma", "CSE", 9.1, 0, 95.0, 91.0, "Female", "Python,ML,SQL"),
        ("ME401", "Arjun Das", "MECH", 6.8, 0, 72.0, 70.0, "Male", "AutoCAD"),
        ("IT202", "Priya Menon", "IT", 7.4, 0, 83.0, 80.0, "Female", "Java,SQL"),
        ("CS104", "Vikram Singh", "CSE", 5.9, 3, 65.0, 60.0, "Male", "C++"),
        ("AI501", "Meera Nair", "AI & DS", 8.3, 0, 90.0, 87.0, "Female", "Python,ML"),
        ("EE601", "Suresh Kumar", "EEE", 7.0, 1, 77.0, 75.0, "Male", "MATLAB"),
    ]
    return pd.DataFrame(rows, columns=STUDENT_COLUMNS)


def results_to_dataframe(results: list[EligibilityResult]) -> pd.DataFrame:
    records = []
    for r in results:
        records.append(
            {
                "Roll No": r.student.roll_no,
                "Name": r.student.name,
                "Branch": r.student.branch.value,
                "CGPA": r.student.cgpa,
                "Backlogs": r.student.active_backlogs,
                "Company": r.company_name,
                "Result": "ELIGIBLE" if r.eligible else "NOT ELIGIBLE",
                "Reasons (if rejected)": "; ".join(r.failed_reasons) if not r.eligible else "-",
            }
        )
    return pd.DataFrame(records)


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")
