"""
engine.py
---------
The eligibility screening engine.

This is the "brain" of the project. It is deliberately built as a small
rule-engine rather than one long if/else block, so that:

  1. Each rule is independently testable and readable.
  2. Adding a new eligibility rule (e.g. "minimum internship count") later
     means adding one function, not rewriting a giant conditional.
  3. A rejected student gets a precise, human-readable reason for every
     rule that failed -- not just a blanket "not eligible".

Rules are plain callables of the shape:
    (Student, CompanyCriteria) -> RuleCheck
registered in RULES below. Swap, remove, or extend that list to change
screening behaviour without touching the engine itself.
"""

from __future__ import annotations

from typing import Callable, Iterable

from models import CompanyCriteria, EligibilityResult, RuleCheck, Student

RuleFunc = Callable[[Student, CompanyCriteria], RuleCheck]


def rule_cgpa(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    passed = student.cgpa >= criteria.min_cgpa
    return RuleCheck(
        rule_name="CGPA",
        passed=passed,
        detail=(
            f"CGPA {student.cgpa:.2f} meets minimum {criteria.min_cgpa:.2f}"
            if passed
            else f"CGPA {student.cgpa:.2f} is below minimum {criteria.min_cgpa:.2f}"
        ),
    )


def rule_backlogs(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    passed = student.active_backlogs <= criteria.max_active_backlogs
    return RuleCheck(
        rule_name="Active Backlogs",
        passed=passed,
        detail=(
            f"{student.active_backlogs} active backlog(s), within limit of "
            f"{criteria.max_active_backlogs}"
            if passed
            else f"{student.active_backlogs} active backlog(s) exceeds limit of "
            f"{criteria.max_active_backlogs}"
        ),
    )


def rule_tenth(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    passed = student.tenth_percent >= criteria.min_tenth_percent
    return RuleCheck(
        rule_name="10th %",
        passed=passed,
        detail=(
            f"10th {student.tenth_percent:.1f}% meets minimum "
            f"{criteria.min_tenth_percent:.1f}%"
            if passed
            else f"10th {student.tenth_percent:.1f}% is below minimum "
            f"{criteria.min_tenth_percent:.1f}%"
        ),
    )


def rule_twelfth(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    passed = student.twelfth_percent >= criteria.min_twelfth_percent
    return RuleCheck(
        rule_name="12th %",
        passed=passed,
        detail=(
            f"12th {student.twelfth_percent:.1f}% meets minimum "
            f"{criteria.min_twelfth_percent:.1f}%"
            if passed
            else f"12th {student.twelfth_percent:.1f}% is below minimum "
            f"{criteria.min_twelfth_percent:.1f}%"
        ),
    )


def rule_branch(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    passed = criteria.branch_allowed(student.branch)
    allowed = (
        "any branch"
        if criteria.allowed_branches is None
        else ", ".join(b.value for b in criteria.allowed_branches)
    )
    return RuleCheck(
        rule_name="Branch",
        passed=passed,
        detail=(
            f"Branch {student.branch.value} is in the allowed list ({allowed})"
            if passed
            else f"Branch {student.branch.value} not in allowed list ({allowed})"
        ),
    )


def rule_skills(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    if not criteria.required_skills:
        return RuleCheck("Skills", True, "No specific skills required")
    missing = [s for s in criteria.required_skills if not student.has_skill(s)]
    passed = not missing
    return RuleCheck(
        rule_name="Skills",
        passed=passed,
        detail=(
            "Has all required skills: " + ", ".join(criteria.required_skills)
            if passed
            else "Missing required skill(s): " + ", ".join(missing)
        ),
    )


def rule_gender(student: Student, criteria: CompanyCriteria) -> RuleCheck:
    if criteria.allowed_gender is None:
        return RuleCheck("Gender", True, "No gender restriction for this drive")
    passed = student.gender.lower() == criteria.allowed_gender.lower()
    return RuleCheck(
        rule_name="Gender",
        passed=passed,
        detail=(
            "Meets gender criterion"
            if passed
            else f"Drive restricted to {criteria.allowed_gender}"
        ),
    )


# The active rule set. Order affects only the order reasons are displayed in.
RULES: tuple[RuleFunc, ...] = (
    rule_cgpa,
    rule_backlogs,
    rule_tenth,
    rule_twelfth,
    rule_branch,
    rule_skills,
    rule_gender,
)


class EligibilityEngine:
    """Screens students against one or more company criteria sets."""

    def __init__(self, rules: Iterable[RuleFunc] = RULES) -> None:
        self._rules: tuple[RuleFunc, ...] = tuple(rules)

    def screen_one(self, student: Student, criteria: CompanyCriteria) -> EligibilityResult:
        checks = tuple(rule(student, criteria) for rule in self._rules)
        eligible = all(c.passed for c in checks)
        return EligibilityResult(
            student=student,
            company_name=criteria.company_name,
            eligible=eligible,
            checks=checks,
        )

    def screen_batch(
        self, students: Iterable[Student], criteria: CompanyCriteria
    ) -> list[EligibilityResult]:
        return [self.screen_one(s, criteria) for s in students]
