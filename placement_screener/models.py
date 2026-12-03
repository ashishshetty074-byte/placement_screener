"""
models.py
---------
Core data models for the Campus Placement Eligibility Screener.

Design notes:
- Student and CompanyCriteria are immutable-ish dataclasses (easy to serialize
  to/from CSV or JSON, easy to test).
- EligibilityResult captures not just a pass/fail, but *why*, so the
  placement cell can explain rejections to students without extra digging.
- No framework code lives here -- this module has zero dependency on
  Streamlit, pandas, or the UI. That keeps the business logic testable in
  isolation and reusable if the UI is ever swapped (CLI, API, etc.).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Branch(str, Enum):
    CSE = "CSE"
    IT = "IT"
    ECE = "ECE"
    EEE = "EEE"
    MECH = "MECH"
    CIVIL = "CIVIL"
    AIDS = "AI & DS"
    AIML = "AI & ML"
    OTHER = "OTHER"


@dataclass(frozen=True)
class Student:
    """A single student record."""

    roll_no: str
    name: str
    branch: Branch
    cgpa: float
    active_backlogs: int
    tenth_percent: float
    twelfth_percent: float
    gender: str = "Not specified"
    skills: tuple[str, ...] = field(default_factory=tuple)

    def has_skill(self, skill: str) -> bool:
        return skill.strip().lower() in {s.lower() for s in self.skills}


@dataclass(frozen=True)
class CompanyCriteria:
    """Eligibility rules defined by a single recruiting company/drive."""

    company_name: str
    min_cgpa: float = 0.0
    max_active_backlogs: int = 999
    min_tenth_percent: float = 0.0
    min_twelfth_percent: float = 0.0
    allowed_branches: Optional[tuple[Branch, ...]] = None  # None = all branches
    required_skills: tuple[str, ...] = field(default_factory=tuple)
    allowed_gender: Optional[str] = None  # None = no restriction

    def branch_allowed(self, branch: Branch) -> bool:
        return self.allowed_branches is None or branch in self.allowed_branches


@dataclass(frozen=True)
class RuleCheck:
    """Result of a single rule evaluation, e.g. 'CGPA >= 7.0'."""

    rule_name: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class EligibilityResult:
    """Full outcome of screening one student against one company's criteria."""

    student: Student
    company_name: str
    eligible: bool
    checks: tuple[RuleCheck, ...]

    @property
    def failed_reasons(self) -> list[str]:
        return [c.detail for c in self.checks if not c.passed]
