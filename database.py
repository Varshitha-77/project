"""
database.py — In-memory library book database with realistic seed data.
Single source of truth for all book records, availability, and waitlists.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Book:
    book_id: str
    title: str
    author: str
    isbn: str
    subjects: List[str]
    course_codes: List[str]
    total_copies: int
    available_copies: int
    edition: str
    publisher: str
    year: int
    description: str
    waitlist: List[str] = field(default_factory=list)

    @property
    def is_available(self) -> bool:
        return self.available_copies > 0

    def to_dict(self) -> dict:
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "isbn": self.isbn,
            "subjects": self.subjects,
            "course_codes": self.course_codes,
            "total_copies": self.total_copies,
            "available_copies": self.available_copies,
            "edition": self.edition,
            "publisher": self.publisher,
            "year": self.year,
            "description": self.description,
            "is_available": self.is_available,
            "waitlist_count": len(self.waitlist),
        }


class LibraryDatabase:
    """In-memory library database."""

    def __init__(self):
        self._books: Dict[str, Book] = {}
        self._seed_data()

    def _seed_data(self):
        seed = [
            Book("B001", "Introduction to Algorithms", "Cormen et al.", "9780262033848",
                 ["algorithms", "data structures", "computer science"],
                 ["CS101", "CS201"], 5, 3, "4th", "MIT Press", 2022,
                 "Comprehensive introduction to algorithms and data structures."),
            Book("B002", "Artificial Intelligence: A Modern Approach", "Russell & Norvig",
                 "9780134610993", ["artificial intelligence", "machine learning", "AI"],
                 ["CS401", "CS501"], 4, 1, "4th", "Pearson", 2020,
                 "Definitive AI textbook covering search, knowledge, planning, and ML."),
            Book("B003", "Deep Learning", "Goodfellow et al.", "9780262035613",
                 ["deep learning", "neural networks", "machine learning", "AI"],
                 ["CS501", "CS601"], 3, 0, "1st", "MIT Press", 2016,
                 "Comprehensive resource on deep learning techniques and architectures."),
            Book("B004", "Python Data Science Handbook", "Jake VanderPlas", "9781491912058",
                 ["data science", "python", "machine learning", "data analysis"],
                 ["DS101", "CS301"], 6, 4, "1st", "O'Reilly", 2016,
                 "Essential tools for working with data in Python: NumPy, Pandas, Matplotlib."),
            Book("B005", "Database System Concepts", "Silberschatz et al.", "9780078022159",
                 ["databases", "SQL", "data management", "DBMS"],
                 ["CS303", "CS403"], 5, 2, "7th", "McGraw-Hill", 2019,
                 "Fundamental concepts of database design, SQL, and transaction management."),
            Book("B006", "Computer Networks", "Tanenbaum & Wetherall", "9780132126953",
                 ["networking", "computer networks", "protocols", "TCP/IP"],
                 ["CS304", "CS404"], 4, 3, "5th", "Pearson", 2011,
                 "Covers all layers of the networking stack from physical to application."),
            Book("B007", "Operating System Concepts", "Silberschatz et al.", "9781119800361",
                 ["operating systems", "OS", "processes", "memory management"],
                 ["CS302", "CS402"], 5, 5, "10th", "Wiley", 2018,
                 "Classic OS textbook covering processes, threads, scheduling, and memory."),
            Book("B008", "Pattern Recognition and Machine Learning", "Christopher Bishop",
                 "9780387310732", ["machine learning", "pattern recognition", "statistics"],
                 ["CS502", "CS601"], 3, 2, "1st", "Springer", 2006,
                 "Rigorous treatment of machine learning via probabilistic graphical models."),
            Book("B009", "Clean Code", "Robert C. Martin", "9780132350884",
                 ["software engineering", "programming", "best practices"],
                 ["SE201", "CS201"], 7, 6, "1st", "Prentice Hall", 2008,
                 "Best practices for writing readable and maintainable code."),
            Book("B010", "The Pragmatic Programmer", "Hunt & Thomas", "9780135957059",
                 ["software engineering", "programming", "career"],
                 ["SE201", "SE301"], 4, 4, "20th Anniversary", "Addison-Wesley", 2019,
                 "Timeless advice for developers on tools, practices, and career growth."),
            Book("B011", "Computer Organization and Architecture", "William Stallings",
                 "9780134997193", ["computer architecture", "hardware", "CPU", "memory"],
                 ["CS201", "CS301"], 4, 3, "11th", "Pearson", 2019,
                 "Covers processor design, memory hierarchy, instruction sets, and I/O."),
            Book("B012", "Calculus: Early Transcendentals", "James Stewart",
                 "9781285741550", ["calculus", "mathematics", "engineering math"],
                 ["MATH101", "MATH201", "CS101"], 8, 5, "8th", "Cengage", 2015,
                 "Comprehensive calculus covering single and multivariable topics."),
            Book("B013", "Linear Algebra and Its Applications", "Gilbert Strang",
                 "9780030105678", ["linear algebra", "mathematics", "data science"],
                 ["MATH201", "CS401", "DS101"], 5, 3, "5th", "Cengage", 2016,
                 "Intuitive approach to linear algebra with CS and data science applications."),
            Book("B014", "Probability and Statistics for Engineering", "Walpole et al.",
                 "9780134115856", ["probability", "statistics", "data science", "math"],
                 ["MATH301", "DS101", "CS401"], 5, 2, "9th", "Pearson", 2016,
                 "Core probability and statistical inference for engineers and scientists."),
            Book("B015", "Natural Language Processing with Python", "Bird et al.",
                 "9780596516499", ["NLP", "natural language processing", "python", "AI"],
                 ["CS501", "CS601"], 3, 1, "1st", "O'Reilly", 2009,
                 "Hands-on NLP introduction using NLTK with practical Python examples."),
        ]
        for book in seed:
            self._books[book.book_id] = book

    # ------------------------------------------------------------------
    # Query Methods
    # ------------------------------------------------------------------
    def get_book(self, book_id: str) -> Optional[Book]:
        return self._books.get(book_id)

    def get_all_books(self) -> List[Book]:
        return list(self._books.values())

    def search_by_subject(self, keywords: List[str]) -> List[Book]:
        kw_lower = [k.lower() for k in keywords]
        results = []
        for book in self._books.values():
            subs = [s.lower() for s in book.subjects]
            if any(kw in sub for kw in kw_lower for sub in subs):
                results.append(book)
        return results

    def search_by_course(self, course_code: str) -> List[Book]:
        cc = course_code.upper()
        return [b for b in self._books.values() if cc in b.course_codes]

    def search_by_title(self, query: str) -> List[Book]:
        q = query.lower()
        return [b for b in self._books.values() if q in b.title.lower()]

    def get_available_books(self) -> List[Book]:
        return [b for b in self._books.values() if b.is_available]

    def get_high_demand_books(self) -> List[Book]:
        return sorted(
            [b for b in self._books.values() if b.available_copies < b.total_copies],
            key=lambda b: b.available_copies / b.total_copies,
        )

    # ------------------------------------------------------------------
    # Mutation Methods
    # ------------------------------------------------------------------
    def checkout_book(self, book_id: str, student_id: str) -> dict:
        book = self._books.get(book_id)
        if not book:
            return {"success": False, "message": f"Book ID {book_id} not found."}
        if book.available_copies > 0:
            book.available_copies -= 1
            return {
                "success": True,
                "message": f"'{book.title}' checked out for student {student_id}.",
                "due_date": "14 days from today",
            }
        return {"success": False, "message": f"'{book.title}' is currently unavailable."}

    def return_book(self, book_id: str) -> dict:
        book = self._books.get(book_id)
        if not book:
            return {"success": False, "message": f"Book ID {book_id} not found."}
        if book.available_copies < book.total_copies:
            book.available_copies += 1
            return {"success": True, "message": f"'{book.title}' returned successfully."}
        return {"success": False, "message": "All copies already accounted for."}

    def add_to_waitlist(self, book_id: str, student_id: str, waitlist_limit: int) -> dict:
        book = self._books.get(book_id)
        if not book:
            return {"success": False, "message": f"Book ID {book_id} not found."}
        if student_id in book.waitlist:
            pos = book.waitlist.index(student_id) + 1
            return {"success": False, "message": f"Already on waitlist at position {pos}."}
        if len(book.waitlist) >= waitlist_limit:
            return {"success": False, "message": "Waitlist is full for this book."}
        book.waitlist.append(student_id)
        return {
            "success": True,
            "message": f"Added to waitlist for '{book.title}'. Position: {len(book.waitlist)}.",
            "position": len(book.waitlist),
        }

    def remove_from_waitlist(self, book_id: str, student_id: str) -> dict:
        book = self._books.get(book_id)
        if not book:
            return {"success": False, "message": f"Book ID {book_id} not found."}
        if student_id not in book.waitlist:
            return {"success": False, "message": "You are not on the waitlist for this book."}
        book.waitlist.remove(student_id)
        return {"success": True, "message": f"Removed from waitlist for '{book.title}'."}
