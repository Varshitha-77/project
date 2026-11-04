"""
nlp_processor.py — Natural language query understanding and intent detection.
Parses free-text student queries into structured intents and extracted entities
without any external NLP library dependency (uses keyword matching + heuristics).
"""

from __future__ import annotations
import re
from dataclasses import dataclass, field
from typing import List, Optional


# ---------------------------------------------------------------------------
# Intent catalogue
# ---------------------------------------------------------------------------
class Intent:
    SEARCH_BOOK       = "search_book"
    RECOMMEND         = "recommend"
    CHECK_AVAILABILITY = "check_availability"
    CHECKOUT          = "checkout"
    RETURN_BOOK       = "return_book"
    WAITLIST_JOIN     = "waitlist_join"
    WAITLIST_LEAVE    = "waitlist_leave"
    VIEW_PROFILE      = "view_profile"
    LIST_HIGH_DEMAND  = "list_high_demand"
    HELP              = "help"
    UNKNOWN           = "unknown"


@dataclass
class ParsedQuery:
    raw_text: str
    intent: str
    keywords: List[str] = field(default_factory=list)
    book_id: Optional[str] = None
    course_code: Optional[str] = None
    student_id: Optional[str] = None
    confidence: float = 0.0


class NLPProcessor:
    """
    Keyword-based NLP processor that maps natural language queries
    to structured intents and extracts relevant entities.
    """

    # Intent trigger patterns
    _INTENT_PATTERNS = [
        (Intent.CHECKOUT,           r"\b(checkout|borrow|issue|take out|get)\b"),
        (Intent.RETURN_BOOK,        r"\b(return|give back|bring back)\b"),
        (Intent.WAITLIST_JOIN,      r"\b(waitlist|wait list|reserve|reservation|put me on)\b"),
        (Intent.WAITLIST_LEAVE,     r"\b(cancel waitlist|remove waitlist|leave waitlist|cancel reservation)\b"),
        (Intent.CHECK_AVAILABILITY, r"\b(available|availability|in stock|how many copies|is .* available)\b"),
        (Intent.RECOMMEND,          r"\b(recommend|suggest|find books|what should I read|help me find|books for|study material)\b"),
        (Intent.LIST_HIGH_DEMAND,   r"\b(high demand|popular|most wanted|trending|out of stock)\b"),
        (Intent.VIEW_PROFILE,       r"\b(my profile|show profile|my courses|my interests)\b"),
        (Intent.SEARCH_BOOK,        r"\b(search|find|look for|show me|list books|books on|about)\b"),
        (Intent.HELP,               r"\b(help|what can you do|commands|options)\b"),
    ]

    # Common subject keywords to extract
    _SUBJECT_KEYWORDS = [
        "algorithms", "data structures", "machine learning", "deep learning",
        "artificial intelligence", "AI", "neural networks", "NLP",
        "natural language processing", "data science", "python", "databases",
        "SQL", "networking", "computer networks", "operating systems",
        "computer architecture", "software engineering", "calculus", "mathematics",
        "linear algebra", "statistics", "probability", "programming",
        "clean code", "pattern recognition",
    ]

    def parse(self, query: str) -> ParsedQuery:
        """Parse a raw query string into a ParsedQuery object."""
        text_lower = query.lower().strip()
        result = ParsedQuery(raw_text=query, intent=Intent.UNKNOWN)

        # --- detect intent ---
        for intent, pattern in self._INTENT_PATTERNS:
            if re.search(pattern, text_lower, re.IGNORECASE):
                result.intent = intent
                result.confidence = 0.85
                break

        # --- extract book ID (e.g. B001, b003) ---
        book_match = re.search(r"\b([Bb]\d{3})\b", query)
        if book_match:
            result.book_id = book_match.group(1).upper()

        # --- extract course code (e.g. CS401, DS101, MATH201) ---
        course_match = re.search(r"\b([A-Z]{2,6}\d{3})\b", query, re.IGNORECASE)
        if course_match:
            result.course_code = course_match.group(1).upper()

        # --- extract student ID (e.g. S001) ---
        student_match = re.search(r"\b([Ss]\d{3})\b", query)
        if student_match:
            result.student_id = student_match.group(1).upper()

        # --- extract subject keywords ---
        found_keywords = []
        for kw in self._SUBJECT_KEYWORDS:
            if kw.lower() in text_lower:
                found_keywords.append(kw.lower())
        result.keywords = found_keywords

        # If we found keywords but intent is still unknown, assume search
        if result.intent == Intent.UNKNOWN and (result.keywords or result.course_code):
            result.intent = Intent.SEARCH_BOOK
            result.confidence = 0.6

        return result

    def extract_topic_from_text(self, text: str) -> List[str]:
        """Return a deduplicated list of subject topics found in free text."""
        text_lower = text.lower()
        return list({kw.lower() for kw in self._SUBJECT_KEYWORDS if kw.lower() in text_lower})
