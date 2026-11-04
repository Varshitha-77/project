"""
user_profile.py — Student profile manager.
Stores and manages student academic profiles used for personalized recommendations.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class StudentProfile:
    student_id: str
    name: str
    course_codes: List[str]          # enrolled courses e.g. ["CS401", "DS101"]
    subjects_of_interest: List[str]  # e.g. ["machine learning", "python"]
    year_of_study: int               # 1–4
    checked_out_books: List[str] = field(default_factory=list)   # book_ids
    reservation_history: List[str] = field(default_factory=list) # book_ids

    def to_dict(self) -> dict:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "course_codes": self.course_codes,
            "subjects_of_interest": self.subjects_of_interest,
            "year_of_study": self.year_of_study,
            "checked_out_books": self.checked_out_books,
            "reservation_history": self.reservation_history,
        }


class UserProfileManager:
    """Manages student profiles in memory."""

    def __init__(self):
        self._profiles: Dict[str, StudentProfile] = {}
        self._seed_profiles()

    def _seed_profiles(self):
        seed = [
            StudentProfile("S001", "Alice Johnson", ["CS401", "CS501", "MATH201"],
                           ["artificial intelligence", "machine learning", "linear algebra"],
                           3, ["B002"], []),
            StudentProfile("S002", "Bob Smith", ["DS101", "CS301", "MATH301"],
                           ["data science", "python", "statistics"],
                           2, ["B004"], ["B013"]),
            StudentProfile("S003", "Carol White", ["CS101", "CS201", "MATH101"],
                           ["algorithms", "data structures", "calculus"],
                           1, [], []),
            StudentProfile("S004", "David Lee", ["CS501", "CS601"],
                           ["deep learning", "NLP", "neural networks"],
                           4, ["B003"], ["B015"]),
            StudentProfile("S005", "Eve Martinez", ["SE201", "CS201"],
                           ["software engineering", "clean code", "best practices"],
                           2, [], []),
        ]
        for profile in seed:
            self._profiles[profile.student_id] = profile

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------
    def get_profile(self, student_id: str) -> Optional[StudentProfile]:
        return self._profiles.get(student_id)

    def create_profile(self, student_id: str, name: str, course_codes: List[str],
                       subjects: List[str], year: int) -> StudentProfile:
        profile = StudentProfile(student_id, name, course_codes, subjects, year)
        self._profiles[student_id] = profile
        return profile

    def update_interests(self, student_id: str, subjects: List[str]) -> bool:
        profile = self._profiles.get(student_id)
        if not profile:
            return False
        profile.subjects_of_interest = subjects
        return True

    def add_course(self, student_id: str, course_code: str) -> bool:
        profile = self._profiles.get(student_id)
        if not profile:
            return False
        if course_code not in profile.course_codes:
            profile.course_codes.append(course_code)
        return True

    def record_checkout(self, student_id: str, book_id: str) -> None:
        profile = self._profiles.get(student_id)
        if profile and book_id not in profile.checked_out_books:
            profile.checked_out_books.append(book_id)

    def record_reservation(self, student_id: str, book_id: str) -> None:
        profile = self._profiles.get(student_id)
        if profile and book_id not in profile.reservation_history:
            profile.reservation_history.append(book_id)

    def list_all_profiles(self) -> List[StudentProfile]:
        return list(self._profiles.values())
