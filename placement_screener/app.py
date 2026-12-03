"""
app.py
------
Streamlit front-end for the Campus Placement Eligibility Screener.

Pages:
  1. Upload Students   - bring in the student dataset (CSV) or load sample data
  2. Company Criteria   - define eligibility rules for a recruiting drive
  3. Run Screening      - execute the engine, see eligible / rejected lists
  4. Dashboard           - summary stats and charts across the run
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

import dashboard as dash
from data_manager import (
    dataframe_to_csv_bytes,
    load_students_csv,
    results_to_dataframe,
    sample_dataframe,
    dataframe_to_students,
)
from engine import EligibilityEngine
from models import Branch, CompanyCriteria

st.set_page_config(
    page_title="Placement Eligibility Screener",
    page_icon="🎓",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Session state initialisation
# ---------------------------------------------------------------------------
if "students" not in st.session_state:
    st.session_state.students = []
if "results" not in st.session_state:
    st.session_state.results = []
if "criteria" not in st.session_state:
    st.session_state.criteria = None
if "history" not in st.session_state:
    st.session_state.history = []  # list[dashboard.ScreeningRun] — one entry per drive screened

ENGINE = EligibilityEngine()

# ---------------------------------------------------------------------------
# Minimal custom styling — keeps the default Streamlit look but tightens it
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
        .metric-card {
            background: #f7f9fc;
            border: 1px solid #e3e8ef;
            border-radius: 10px;
            padding: 1rem 1.2rem;
        }
        .eligible-badge {
            background: #16a765; color: white; padding: 2px 10px;
            border-radius: 12px; font-size: 0.8rem; font-weight: 600;
        }
        .rejected-badge {
            background: #fb4c2f; color: white; padding: 2px 10px;
            border-radius: 12px; font-size: 0.8rem; font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎓 Campus Placement Eligibility Screener")
st.caption(
    "Screen a batch of students against a company's placement criteria in one click, "
    "with a clear, per-rule reason for every rejection."
)

page = st.sidebar.radio(
    "Navigate",
    ["1 · Upload Students", "2 · Company Criteria", "3 · Run Screening", "4 · Dashboard"],
)

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Students loaded:** {len(st.session_state.students)}")
st.sidebar.markdown(
    f"**Criteria set:** {st.session_state.criteria.company_name if st.session_state.criteria else '— none —'}"
)

# ---------------------------------------------------------------------------
# PAGE 1 — Upload Students
# ---------------------------------------------------------------------------
if page.startswith("1"):
    st.header("Step 1 — Load Student Data")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Option A: Upload your CSV")
        st.write(
            "Required columns: `roll_no, name, branch, cgpa, active_backlogs, "
            "tenth_percent, twelfth_percent, gender, skills`"
        )
        uploaded = st.file_uploader("Upload student CSV", type=["csv"])
        if uploaded is not None:
            students, skipped = load_students_csv(uploaded)
            st.session_state.students = students
            st.success(f"Loaded {len(students)} students.")
            if skipped:
                st.warning(f"Skipped {skipped} row(s) with missing/invalid data.")

    with col2:
        st.subheader("Option B: Use sample data")
        st.write("No file handy? Load a ready-made sample batch of 10 students.")
        if st.button("Load sample dataset"):
            df = sample_dataframe()
            st.session_state.students = dataframe_to_students(df)
            st.success(f"Loaded {len(st.session_state.students)} sample students.")

        st.download_button(
            "Download sample CSV template",
            data=dataframe_to_csv_bytes(sample_dataframe()),
            file_name="sample_students.csv",
            mime="text/csv",
        )

    if st.session_state.students:
        st.subheader("Preview")
        preview_df = pd.DataFrame(
            [
                {
                    "Roll No": s.roll_no,
                    "Name": s.name,
                    "Branch": s.branch.value,
                    "CGPA": s.cgpa,
                    "Backlogs": s.active_backlogs,
                    "10th %": s.tenth_percent,
                    "12th %": s.twelfth_percent,
                    "Gender": s.gender,
                    "Skills": ", ".join(s.skills),
                }
                for s in st.session_state.students
            ]
        )
        st.dataframe(preview_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# PAGE 2 — Company Criteria
# ---------------------------------------------------------------------------
elif page.startswith("2"):
    st.header("Step 2 — Define Company Eligibility Criteria")

    with st.form("criteria_form"):
        company_name = st.text_input("Company / Drive name", value="Acme Technologies")

        c1, c2, c3 = st.columns(3)
        with c1:
            min_cgpa = st.number_input("Minimum CGPA", 0.0, 10.0, 7.0, 0.1)
            max_backlogs = st.number_input("Max active backlogs allowed", 0, 20, 0, 1)
        with c2:
            min_tenth = st.number_input("Minimum 10th %", 0.0, 100.0, 60.0, 1.0)
            min_twelfth = st.number_input("Minimum 12th %", 0.0, 100.0, 60.0, 1.0)
        with c3:
            gender_choice = st.selectbox("Gender restriction", ["None", "Male", "Female"])
            branches = st.multiselect(
                "Allowed branches (leave empty = all)",
                [b.value for b in Branch if b != Branch.OTHER],
            )

        skills_raw = st.text_input(
            "Required skills (comma separated, leave blank if none)", value=""
        )

        submitted = st.form_submit_button("Save Criteria", type="primary")

        if submitted:
            allowed_branches = (
                tuple(Branch(b) for b in branches) if branches else None
            )
            required_skills = tuple(
                s.strip() for s in skills_raw.split(",") if s.strip()
            )
            st.session_state.criteria = CompanyCriteria(
                company_name=company_name.strip() or "Unnamed Drive",
                min_cgpa=min_cgpa,
                max_active_backlogs=max_backlogs,
                min_tenth_percent=min_tenth,
                min_twelfth_percent=min_twelfth,
                allowed_branches=allowed_branches,
                required_skills=required_skills,
                allowed_gender=None if gender_choice == "None" else gender_choice,
            )
            st.success(f"Criteria saved for **{company_name}**. Go to Step 3 to run screening.")

    if st.session_state.criteria:
        st.subheader("Current criteria")
        cr = st.session_state.criteria
        st.json(
            {
                "company_name": cr.company_name,
                "min_cgpa": cr.min_cgpa,
                "max_active_backlogs": cr.max_active_backlogs,
                "min_tenth_percent": cr.min_tenth_percent,
                "min_twelfth_percent": cr.min_twelfth_percent,
                "allowed_branches": [b.value for b in cr.allowed_branches]
                if cr.allowed_branches
                else "All",
                "required_skills": list(cr.required_skills) or "None",
                "allowed_gender": cr.allowed_gender or "No restriction",
            }
        )

# ---------------------------------------------------------------------------
# PAGE 3 — Run Screening
# ---------------------------------------------------------------------------
elif page.startswith("3"):
    st.header("Step 3 — Run Screening")

    if not st.session_state.students:
        st.warning("No students loaded yet. Go to Step 1 first.")
    elif not st.session_state.criteria:
        st.warning("No criteria defined yet. Go to Step 2 first.")
    else:
        if st.button("▶ Run Eligibility Screening", type="primary"):
            st.session_state.results = ENGINE.screen_batch(
                st.session_state.students, st.session_state.criteria
            )
            st.session_state.history.append(
                dash.make_run(st.session_state.criteria.company_name, st.session_state.results)
            )

        if st.session_state.results:
            results = st.session_state.results
            eligible = [r for r in results if r.eligible]
            rejected = [r for r in results if not r.eligible]

            m1, m2, m3 = st.columns(3)
            m1.metric("Total screened", len(results))
            m2.metric("Eligible", len(eligible))
            m3.metric("Not eligible", len(rejected))

            tab1, tab2 = st.tabs(["✅ Eligible", "❌ Not Eligible"])

            with tab1:
                if eligible:
                    for r in eligible:
                        st.markdown(
                            f"**{r.student.name}** ({r.student.roll_no}) — "
                            f"{r.student.branch.value}, CGPA {r.student.cgpa:.2f} "
                            f"<span class='eligible-badge'>ELIGIBLE</span>",
                            unsafe_allow_html=True,
                        )
                else:
                    st.info("No students met all criteria.")

            with tab2:
                for r in rejected:
                    with st.expander(f"{r.student.name} ({r.student.roll_no}) — NOT ELIGIBLE"):
                        for reason in r.failed_reasons:
                            st.write(f"- {reason}")

            st.subheader("Export")
            result_df = results_to_dataframe(results)
            st.download_button(
                "Download full results as CSV",
                data=dataframe_to_csv_bytes(result_df),
                file_name=f"{st.session_state.criteria.company_name.replace(' ', '_')}_screening_results.csv",
                mime="text/csv",
            )

# ---------------------------------------------------------------------------
# PAGE 4 — Dashboard
# ---------------------------------------------------------------------------
elif page.startswith("4"):
    st.header("Step 4 — Dashboard")

    if not st.session_state.results:
        st.info("Run a screening in Step 3 to see the dashboard.")
    else:
        results = st.session_state.results
        current_company = st.session_state.criteria.company_name if st.session_state.criteria else "Current drive"
        k = dash.kpis(results)

        st.caption(f"Showing results for the latest run: **{current_company}**")

        # --- KPI row ---------------------------------------------------------
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Total screened", k["total"])
        m2.metric("Eligible", k["eligible"])
        m3.metric("Not eligible", k["rejected"])
        m4.metric("Eligibility rate", f'{k["eligibility_rate"]}%')
        m5.metric("Avg CGPA (batch)", k["avg_cgpa"])

        st.markdown("---")

        # --- Row 1: pie + CGPA distribution -----------------------------------
        c1, c2 = st.columns([1, 2])
        with c1:
            st.subheader("Eligible vs Not Eligible")
            st.plotly_chart(dash.eligibility_pie(results), use_container_width=True)
        with c2:
            st.subheader("CGPA distribution")
            st.plotly_chart(dash.cgpa_distribution(results), use_container_width=True)

        # --- Row 2: rejection reasons + backlog distribution -------------------
        c3, c4 = st.columns(2)
        with c3:
            st.subheader("Top rejection reasons")
            reasons_fig = dash.rejection_reasons_chart(results)
            if reasons_fig is not None:
                st.plotly_chart(reasons_fig, use_container_width=True)
            else:
                st.info("No rejections — everyone passed!")
        with c4:
            st.subheader("Backlog distribution")
            st.plotly_chart(dash.backlog_distribution(results), use_container_width=True)

        # --- Row 3: branch-wise pass rate --------------------------------------
        st.subheader("Branch-wise pass rate")
        branch_df = dash.branch_breakdown(results)
        bc1, bc2 = st.columns([2, 1])
        with bc1:
            branch_fig = dash.branch_pass_rate_chart(branch_df)
            if branch_fig is not None:
                st.plotly_chart(branch_fig, use_container_width=True)
        with bc2:
            st.dataframe(branch_df, use_container_width=True, hide_index=True)

        # --- Row 4: cross-drive comparison, if more than one drive screened ----
        if len(st.session_state.history) > 1:
            st.markdown("---")
            st.subheader("📊 Comparison across drives screened this session")
            hist_fig = dash.history_comparison_chart(st.session_state.history)
            if hist_fig is not None:
                st.plotly_chart(hist_fig, use_container_width=True)
            st.dataframe(
                dash.history_summary(st.session_state.history),
                use_container_width=True,
                hide_index=True,
            )

st.sidebar.markdown("---")
st.sidebar.caption("Built with Python + Streamlit · Rule-based eligibility engine")
