# 🎓 Campus Placement Eligibility Screener

A Python application that automatically checks which students are eligible for a company's campus placement drive, and explains exactly why any student was rejected.

Built with **Python**, **Streamlit**, **Pandas** and **Plotly**.

---

## 📌 Problem

Every company visiting a campus sets its own eligibility criteria: minimum CGPA, maximum backlogs, 10th/12th percentage, eligible branches, required skills and sometimes gender-specific rules. Placement cells usually check hundreds of students against these rules by hand in spreadsheets, which is slow and error-prone.

## 💡 Solution

This tool lets the placement cell upload student data, enter a company's criteria in a form, and instantly get:

- a list of **eligible** students
- a list of **not eligible** students, each with the **exact reasons** they failed
- an **analytics dashboard** summarising the drive
- a **CSV export** of the results

---

## ✨ Features

- **CSV upload** of student records, or a built-in sample dataset of 10 students
- **Bad-data handling**: rows with missing or invalid values are skipped, and the app shows how many were skipped
- **Configurable criteria per company**: minimum CGPA, maximum active backlogs, minimum 10th and 12th %, allowed branches, required skills, gender restriction
- **Rule-based engine**: each criterion is its own function, so new rules are easy to add
- **Transparent results**: every rejection lists the specific rule(s) failed, for example `CGPA 6.20 is below minimum 7.00`
- **Dashboard**: KPI cards, eligible vs not eligible chart, CGPA distribution, rejection reasons, backlog distribution, branch-wise pass rate
- **Cross-drive comparison**: screen several companies in one session and compare eligibility rates side by side
- **CSV export** of full results

---

## 🛠️ Tech Stack

| Purpose | Technology |
|---|---|
| Language | Python 3.9+ |
| User interface | Streamlit |
| Data handling | Pandas |
| Charts | Plotly |

---

## 📁 Project Structure

```
placement_screener/
├── app.py               # Streamlit UI (Upload, Criteria, Screening, Dashboard pages)
├── models.py            # Student, CompanyCriteria, RuleCheck, EligibilityResult
├── engine.py            # Rule-based eligibility engine
├── data_manager.py      # CSV import/export and sample data
├── dashboard.py         # KPIs, Plotly charts, cross-drive comparison
├── sample_students.csv  # Sample data to try the app
├── requirements.txt     # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/placement-screener.git
cd placement-screener
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run app.py
```

Open the local URL Streamlit prints (usually `http://localhost:8501`).

---

## 📖 How to Use

1. **Upload Students**: upload your CSV, or click **Load sample dataset**.
2. **Company Criteria**: enter the company name and eligibility rules, then click **Save Criteria**.
3. **Run Screening**: click **Run Eligibility Screening**. View the Eligible and Not Eligible tabs, expand a rejected student to see the reasons, and download the results as CSV.
4. **Dashboard**: view charts and statistics. Screen a second company to see the cross-drive comparison.

---

## 📄 Student CSV Format

Your CSV must have these columns:

| Column | Type | Example |
|---|---|---|
| `roll_no` | text | `CS101` |
| `name` | text | `Ananya Rao` |
| `branch` | text | `CSE` |
| `cgpa` | decimal | `8.7` |
| `active_backlogs` | integer | `0` |
| `tenth_percent` | decimal | `92.0` |
| `twelfth_percent` | decimal | `89.5` |
| `gender` | text | `Female` |
| `skills` | comma-separated text | `Python,SQL` |

Supported branches: `CSE`, `IT`, `ECE`, `EEE`, `MECH`, `CIVIL`, `AI & DS`, `AI & ML`. Any other value is treated as `OTHER`.

A ready-made file is included as `sample_students.csv`.

---

## 🧠 How the Eligibility Engine Works

Each rule is a small function that takes a student and a company's criteria and returns a pass/fail result with a reason:

| Rule | Passes when |
|---|---|
| CGPA | student CGPA ≥ company minimum |
| Active Backlogs | student backlogs ≤ company limit |
| 10th % | student 10th % ≥ company minimum |
| 12th % | student 12th % ≥ company minimum |
| Branch | student branch is in the allowed list (or any branch is allowed) |
| Skills | student has every required skill (or none are required) |
| Gender | matches the drive's restriction (or there is none) |

A student is **eligible only if every rule passes**.

### Adding a new rule

1. Write a function in `engine.py` with this shape: `(Student, CompanyCriteria) -> RuleCheck`
2. Add it to the `RULES` tuple.

No other code needs to change.

---

## 🧪 Testing Checklist

- Load the sample dataset and confirm 10 students appear.
- Upload a CSV with one invalid row and confirm it is skipped with a warning.
- Set strict criteria (CGPA ≥ 8.0, 0 backlogs, Python required) and check the Eligible list by hand.
- Expand rejected students and confirm the reasons are correct.
- Screen a second company and confirm the comparison chart appears on the Dashboard.
- Set Min CGPA to 10.0 and confirm everyone is rejected without errors.
- Run screening with no students loaded and confirm a warning appears instead of a crash.

---

## ⚠️ Limitations

- Data is held in the browser session only and is lost on refresh; there is no database yet.
- No login or user roles.
- No direct integration with a college's student information system.

## 🔮 Future Improvements

- Database storage (SQLite or PostgreSQL)
- Login for placement staff and a self-check portal for students
- PDF report export
- Email or SMS notifications to students
- Integration with institutional records

---

## 👤 Author

**Ashish Shetty** (4MT25CS031)
Department of Computer Science and Engineering
Mangalore Institute of Technology & Engineering, Moodbidri

Guide: Dr. Bharath Kumar M
