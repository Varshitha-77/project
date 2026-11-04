"""
availability.py — Real-time book availability checker and reservation manager.
Handles checkout, return, waitlist join/leave, and availability status reporting.
"""

from __future__ import annotations
from typing import List

from database import Book, LibraryDatabase
from user_profile import UserProfileManager
from config import Config


class AvailabilityManager:
    """
    Manages real-time availability queries, checkouts, returns,
    and student waitlist operations.
    """

    def __init__(self, db: LibraryDatabase, profile_manager: UserProfileManager, config: Config):
        self._db = db
        self._profiles = profile_manager
        self._config = config

    # ------------------------------------------------------------------
    # Availability Queries
    # ------------------------------------------------------------------
    def check_availability(self, book_id: str) -> dict:
        """Return availability details for a specific book."""
        book = self._db.get_book(book_id)
        if not book:
            return {"found": False, "message": f"No book found with ID '{book_id}'."}

        status = "Available" if book.is_available else "Unavailable"
        return {
            "found": True,
            "book_id": book.book_id,
            "title": book.title,
            "author": book.author,
            "status": status,
            "available_copies": book.available_copies,
            "total_copies": book.total_copies,
            "waitlist_count": len(book.waitlist),
            "message": (
                f"'{book.title}' — {book.available_copies}/{book.total_copies} copies available."
                if book.is_available
                else f"'{book.title}' is currently unavailable. "
                     f"{len(book.waitlist)} student(s) on waitlist."
            ),
        }

    def get_available_books_summary(self) -> List[dict]:
        """Return a summary list of all currently available books."""
        return [b.to_dict() for b in self._db.get_available_books()]

    def get_high_demand_summary(self) -> List[dict]:
        """Return books sorted by demand (lowest availability ratio first)."""
        return [b.to_dict() for b in self._db.get_high_demand_books()]

    # ------------------------------------------------------------------
    # Checkout & Return
    # ------------------------------------------------------------------
    def checkout(self, book_id: str, student_id: str) -> dict:
        """Attempt to check out a book for a student."""
        result = self._db.checkout_book(book_id, student_id)
        if result["success"]:
            self._profiles.record_checkout(student_id, book_id)
        return result

    def return_book(self, book_id: str, student_id: str) -> dict:
        """Process a book return."""
        result = self._db.return_book(book_id)
        if result["success"]:
            profile = self._profiles.get_profile(student_id)
            if profile and book_id in profile.checked_out_books:
                profile.checked_out_books.remove(book_id)
            # Notify first person on waitlist
            book = self._db.get_book(book_id)
            if book and book.waitlist:
                next_student = book.waitlist[0]
                result["notification"] = (
                    f"Student {next_student} on waitlist has been notified "
                    f"that '{book.title}' is now available."
                )
        return result

    # ------------------------------------------------------------------
    # Waitlist Operations
    # ------------------------------------------------------------------
    def join_waitlist(self, book_id: str, student_id: str) -> dict:
        """Add a student to the waitlist for an unavailable book."""
        book = self._db.get_book(book_id)
        if not book:
            return {"success": False, "message": f"Book '{book_id}' not found."}
        if book.is_available:
            return {
                "success": False,
                "message": f"'{book.title}' is currently available — no need to waitlist. You can check it out directly.",
            }
        result = self._db.add_to_waitlist(book_id, student_id, self._config.WAITLIST_LIMIT)
        if result["success"]:
            self._profiles.record_reservation(student_id, book_id)
        return result

    def leave_waitlist(self, book_id: str, student_id: str) -> dict:
        """Remove a student from the waitlist."""
        return self._db.remove_from_waitlist(book_id, student_id)

    def waitlist_position(self, book_id: str, student_id: str) -> dict:
        """Return a student's position in the waitlist."""
        book = self._db.get_book(book_id)
        if not book:
            return {"found": False, "message": f"Book '{book_id}' not found."}
        if student_id not in book.waitlist:
            return {"found": False, "message": "You are not on the waitlist for this book."}
        pos = book.waitlist.index(student_id) + 1
        return {
            "found": True,
            "position": pos,
            "total_waiting": len(book.waitlist),
            "message": f"You are at position {pos} of {len(book.waitlist)} on the waitlist for '{book.title}'.",
        }
