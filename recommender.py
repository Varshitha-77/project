"""
recommender.py — Personalized book recommendation engine.
Scores and ranks books based on student profile, subjects, courses, and availability.
"""

from __future__ import annotations
from typing import List, Tuple

from database import Book, LibraryDatabase
from user_profile import StudentProfile


class RecommendationEngine:
    """
    Scores books for a student using a weighted combination of:
      - Subject overlap with student interests
      - Course code match with enrolled courses
      - Availability bonus (available books ranked higher)
      - Recency bonus (newer editions preferred)
    """

    WEIGHT_SUBJECT   = 3.0
    WEIGHT_COURSE    = 2.5
    WEIGHT_AVAILABLE = 1.5
    WEIGHT_RECENCY   = 0.5
    WEIGHT_KEYWORD   = 2.0

    def __init__(self, db: LibraryDatabase):
        self._db = db

    def recommend_for_profile(
        self,
        profile: StudentProfile,
        max_results: int = 5,
        exclude_checked_out: bool = True,
    ) -> List[Book]:
        """Return top-N books recommended for a student profile."""
        all_books = self._db.get_all_books()
        already_has = set(profile.checked_out_books)
        scored: List[Tuple[float, Book]] = []

        for book in all_books:
            if exclude_checked_out and book.book_id in already_has:
                continue
            score = self._score(book, profile.subjects_of_interest, profile.course_codes)
            scored.append((score, book))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [book for _, book in scored[:max_results]]

    def recommend_by_keywords(
        self,
        keywords: List[str],
        max_results: int = 5,
    ) -> List[Book]:
        """Return top-N books relevant to the given subject keywords."""
        all_books = self._db.get_all_books()
        scored: List[Tuple[float, Book]] = []

        for book in all_books:
            score = self._score(book, keywords, [])
            if score > 0:
                scored.append((score, book))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [book for _, book in scored[:max_results]]

    def recommend_by_course(
        self,
        course_code: str,
        max_results: int = 5,
    ) -> List[Book]:
        """Return books recommended for a specific course."""
        books = self._db.search_by_course(course_code)
        books.sort(key=lambda b: (b.is_available, b.year), reverse=True)
        return books[:max_results]

    # ------------------------------------------------------------------
    # Internal Scoring
    # ------------------------------------------------------------------
    def _score(
        self,
        book: Book,
        interests: List[str],
        enrolled_courses: List[str],
    ) -> float:
        score = 0.0
        book_subjects_lower = [s.lower() for s in book.subjects]
        interests_lower = [i.lower() for i in interests]
        enrolled_upper = [c.upper() for c in enrolled_courses]

        # Subject overlap
        for interest in interests_lower:
            for subject in book_subjects_lower:
                if interest in subject or subject in interest:
                    score += self.WEIGHT_SUBJECT
                    break

        # Partial keyword match
        for interest in interests_lower:
            for subject in book_subjects_lower:
                if any(word in subject for word in interest.split()):
                    score += self.WEIGHT_KEYWORD * 0.5

        # Course code match
        for course in enrolled_upper:
            if course in book.course_codes:
                score += self.WEIGHT_COURSE

        # Availability bonus
        if book.is_available:
            score += self.WEIGHT_AVAILABLE

        # Recency bonus (normalize year 2000–2026)
        score += self.WEIGHT_RECENCY * ((book.year - 2000) / 26)

        return score
