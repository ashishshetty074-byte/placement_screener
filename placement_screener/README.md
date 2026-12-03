# 🎓 Campus Placement Eligibility Screener

A small, cleanly-architected Python tool that automatically checks whether
students meet a recruiting company's eligibility criteria for a campus
placement drive — instead of a placement cell doing it by hand in a
spreadsheet.

## How to run it

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

## Project structure

```
placement_screener/
├── app.py            # Streamlit UI (4 pages: Upload, Criteria, Screen, Dashboard)
├── models.py          # Student, CompanyCriteria, EligibilityResult data models
├── engine.py           # Rule-based eligibility engine (the "brain")
├── data_manager.py      # CSV import/export, sample data
├── dashboard.py          # Analytics layer — KPIs, plotly charts, cross-drive history
├── requirements.txt
└── README.md
```

## Why it's built this way (not just one script)

- **`models.py`** has zero UI or file-handling code — just data shapes. This
  means the business logic can be unit tested and reused (CLI, API, etc.)
  without dragging Streamlit along.
- **`engine.py`** implements eligibility checks as small, independent rule
  functions (`rule_cgpa`, `rule_backlogs`, `rule_branch`, ...) instead of one
  giant if/else block. Adding a new rule (e.g. "minimum internships") means
  writing one function and adding it to the `RULES` tuple — nothing else
  changes.
- **Every rejection comes with reasons.** `EligibilityResult.failed_reasons`
  lists exactly which rule(s) a student failed and why, so the placement
  cell (or the student) isn't left guessing.
- **Messy data doesn't crash the app.** `data_manager.load_students_csv`
  skips unparsable rows and reports how many were skipped, since real
  spreadsheets always have a few bad rows.

## How to use it

1. **Upload Students** — bring in a CSV (`roll_no, name, branch, cgpa,
   active_backlogs, tenth_percent, twelfth_percent, gender, skills`), or
   click "Load sample dataset" to try it instantly with 10 sample students.
2. **Company Criteria** — set the minimum CGPA, backlog limit, 10th/12th %
   cutoffs, allowed branches, required skills, and gender restriction (if
   any) for a specific company's drive.
3. **Run Screening** — one click runs every student through every rule.
   Results split into Eligible / Not Eligible tabs, each rejection expandable
   to show exact reasons. Export the full result table as CSV.
4. **Dashboard** — a full analytics view of the latest run:
   - KPI cards: total screened, eligible, not eligible, eligibility rate %, average CGPA
   - Eligible vs Not Eligible donut chart
   - CGPA distribution histogram, split by eligibility
   - Top rejection reasons (which rule fails students most often)
   - Backlog distribution
   - Branch-wise pass rate chart + table
   - **Cross-drive comparison** — if you screen students against more than
     one company in the same session, a comparison chart shows eligibility
     rate side-by-side across all drives run so far.

## Extending it

- **New rule:** write a function `(Student, CompanyCriteria) -> RuleCheck` in
  `engine.py` and add it to the `RULES` tuple.
- **New student field:** add it to the `Student` dataclass in `models.py`,
  then update `data_manager.dataframe_to_students` to parse it from CSV.
- **Persistent storage:** currently data lives in Streamlit's session state
  (resets on refresh). Swapping in SQLite would only touch `data_manager.py`.
