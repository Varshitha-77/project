"""
agent.py — Core Library AI Agent powered by IBM Granite via watsonx.ai.
Orchestrates NLP parsing, recommendation, availability, and Granite LLM responses.
"""

from __future__ import annotations
from typing import Optional

from config import Config
from database import LibraryDatabase
from user_profile import UserProfileManager
from nlp_processor import NLPProcessor, Intent
from recommender import RecommendationEngine
from availability import AvailabilityManager


class LibraryAIAgent:
    """
    Main agent that:
    1. Parses student queries via NLPProcessor
    2. Routes to the correct subsystem (recommender / availability)
    3. Calls IBM Granite (watsonx.ai) to generate a natural language response
    4. Falls back to rule-based responses when credentials are absent
    """

    HELP_TEXT = """
I can help you with:
  * Recommend books  : "Recommend books for machine learning"
  * Search books     : "Find books on databases" / "Search for CS401 books"
  * Check available  : "Is B002 available?" / "Show available books"
  * High demand      : "Show high demand books"
  * Checkout         : "Checkout B004 for S002"
  * Return           : "Return B004 for S002"
  * Join waitlist    : "Add me to waitlist for B003" (student ID required)
  * Leave waitlist   : "Remove me from waitlist for B003"
  * My profile       : "Show profile S001"
  * Help             : "help"
"""

    def __init__(self):
        self.config = Config()
        self._granite_available = self.config.validate()
        self._db = LibraryDatabase()
        self._profiles = UserProfileManager()
        self._nlp = NLPProcessor()
        self._recommender = RecommendationEngine(self._db)
        self._availability = AvailabilityManager(self._db, self._profiles, self.config)
        self._granite_client = None

        if self._granite_available:
            self._init_granite()

    # ------------------------------------------------------------------
    # IBM Granite Initialisation
    # ------------------------------------------------------------------
    def _init_granite(self):
        """Initialise IBM watsonx.ai ModelInference client (chat API)."""
        try:
            from ibm_watsonx_ai import Credentials
            from ibm_watsonx_ai.foundation_models import ModelInference

            credentials = Credentials(
                url=self.config.WATSONX_URL,
                api_key=self.config.WATSONX_API_KEY,
            )
            self._granite_client = ModelInference(
                model_id=self.config.GRANITE_MODEL_ID,
                credentials=credentials,
                project_id=self.config.WATSONX_PROJECT_ID,
            )
            print("[Agent] IBM Granite model initialised successfully.")
        except Exception as exc:
            print(f"[Agent] WARNING: Could not initialise Granite client: {exc}")
            self._granite_client = None
            self._granite_available = False

    # ------------------------------------------------------------------
    # Public Chat Entry Point
    # ------------------------------------------------------------------
    def chat(self, user_input: str, active_student_id: Optional[str] = None) -> str:
        """Process a student query and return an agent response."""
        parsed = self._nlp.parse(user_input)

        # Resolve student id: from parsed query or from active session
        student_id = parsed.student_id or active_student_id

        # Route to handler
        data = self._route(parsed, student_id)

        # Generate response via Granite or fallback
        return self._generate_response(user_input, parsed.intent, data)

    # ------------------------------------------------------------------
    # Intent Routing
    # ------------------------------------------------------------------
    def _route(self, parsed, student_id: Optional[str]) -> dict:
        intent = parsed.intent

        if intent == Intent.HELP:
            return {"type": "help", "text": self.HELP_TEXT}

        if intent == Intent.SEARCH_BOOK:
            if parsed.course_code:
                books = self._db.search_by_course(parsed.course_code)
            elif parsed.keywords:
                books = self._db.search_by_subject(parsed.keywords)
            else:
                books = self._db.search_by_title(parsed.raw_text)
            return {"type": "book_list", "books": [b.to_dict() for b in books]}

        if intent == Intent.RECOMMEND:
            if student_id:
                profile = self._profiles.get_profile(student_id)
                if profile:
                    books = self._recommender.recommend_for_profile(
                        profile, self.config.MAX_RECOMMENDATIONS
                    )
                    return {"type": "recommendations", "books": [b.to_dict() for b in books],
                            "student": profile.name}
            if parsed.keywords:
                books = self._recommender.recommend_by_keywords(
                    parsed.keywords, self.config.MAX_RECOMMENDATIONS
                )
                return {"type": "recommendations", "books": [b.to_dict() for b in books]}
            if parsed.course_code:
                books = self._recommender.recommend_by_course(
                    parsed.course_code, self.config.MAX_RECOMMENDATIONS
                )
                return {"type": "recommendations", "books": [b.to_dict() for b in books]}
            return {"type": "error", "message": "Please specify a topic, course, or student ID for recommendations."}

        if intent == Intent.CHECK_AVAILABILITY:
            if parsed.book_id:
                return {"type": "availability", "data": self._availability.check_availability(parsed.book_id)}
            return {"type": "available_list", "books": self._availability.get_available_books_summary()}

        if intent == Intent.LIST_HIGH_DEMAND:
            return {"type": "high_demand", "books": self._availability.get_high_demand_summary()}

        if intent == Intent.CHECKOUT:
            if not parsed.book_id or not student_id:
                return {"type": "error", "message": "Please provide both a Book ID (e.g. B004) and a Student ID (e.g. S002) to checkout."}
            return {"type": "checkout", "data": self._availability.checkout(parsed.book_id, student_id)}

        if intent == Intent.RETURN_BOOK:
            if not parsed.book_id or not student_id:
                return {"type": "error", "message": "Please provide both a Book ID and Student ID to return a book."}
            return {"type": "return", "data": self._availability.return_book(parsed.book_id, student_id)}

        if intent == Intent.WAITLIST_JOIN:
            if not parsed.book_id or not student_id:
                return {"type": "error", "message": "Please provide a Book ID and Student ID to join the waitlist."}
            return {"type": "waitlist_join", "data": self._availability.join_waitlist(parsed.book_id, student_id)}

        if intent == Intent.WAITLIST_LEAVE:
            if not parsed.book_id or not student_id:
                return {"type": "error", "message": "Please provide a Book ID and Student ID to leave the waitlist."}
            return {"type": "waitlist_leave", "data": self._availability.leave_waitlist(parsed.book_id, student_id)}

        if intent == Intent.VIEW_PROFILE:
            if not student_id:
                return {"type": "error", "message": "Please provide a Student ID (e.g. S001) to view a profile."}
            profile = self._profiles.get_profile(student_id)
            if not profile:
                return {"type": "error", "message": f"No profile found for student ID '{student_id}'."}
            return {"type": "profile", "data": profile.to_dict()}

        return {"type": "unknown", "message": "I didn't understand that. Type 'help' to see what I can do."}

    # ------------------------------------------------------------------
    # Response Generation
    # ------------------------------------------------------------------
    def _generate_response(self, user_input: str, intent: str, data: dict) -> str:
        """Use IBM Granite to generate a response, or fall back to rule-based."""
        if self._granite_client:
            return self._granite_response(user_input, intent, data)
        return self._fallback_response(intent, data)

    def _granite_response(self, user_input: str, intent: str, data: dict) -> str:
        """Build a prompt for IBM Granite and return its response via chat API."""
        system_msg = (
            "You are a helpful Library AI Agent at a university library. "
            "Your role is to help students find books, check availability, "
            "get recommendations, and manage checkouts. "
            "Be friendly, concise, and accurate. "
            "Always reference the specific books and data provided to you."
        )
        user_msg = self._build_granite_prompt(user_input, intent, data)
        messages = [
            {"role": "system", "content": system_msg},
            {"role": "user",   "content": user_msg},
        ]
        try:
            result = self._granite_client.chat(
                messages=messages,
                params={
                    "max_tokens": self.config.MAX_NEW_TOKENS,
                    "temperature": self.config.TEMPERATURE,
                    "top_p": self.config.TOP_P,
                },
            )
            # Extract text from chat response
            text = (
                result.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "")
                .strip()
            )
            return text if text else self._fallback_response(intent, data)
        except Exception as exc:
            print(f"[Agent] Granite API error: {exc}")
            return self._fallback_response(intent, data)

    def _build_granite_prompt(self, user_input: str, intent: str, data: dict) -> str:
        """Build a concise Granite prompt that includes structured library data."""
        data_summary = self._summarise_data(intent, data)
        return (
            f"You are a helpful Library AI Agent at a university. "
            f"A student asked: \"{user_input}\"\n\n"
            f"Here is the relevant library data:\n{data_summary}\n\n"
            f"Respond in a friendly, concise, helpful manner. "
            f"If books are listed, summarise the top picks with title and author. "
            f"If an action was taken (checkout/return/waitlist), confirm it clearly."
        )

    def _summarise_data(self, intent: str, data: dict) -> str:
        """Convert structured data dict to a text summary for the Granite prompt."""
        dtype = data.get("type", "")

        if dtype in ("book_list", "recommendations", "available_list", "high_demand"):
            books = data.get("books", [])
            if not books:
                return "No books found matching the criteria."
            lines = []
            for b in books[:5]:
                avail = "Available" if b.get("is_available") else "Unavailable"
                lines.append(f"- [{b['book_id']}] {b['title']} by {b['author']} ({avail})")
            return "\n".join(lines)

        if dtype == "availability":
            d = data.get("data", {})
            return d.get("message", "No availability info.")

        if dtype in ("checkout", "return", "waitlist_join", "waitlist_leave"):
            d = data.get("data", {})
            return d.get("message", "Action completed.")

        if dtype == "profile":
            d = data.get("data", {})
            return (f"Student: {d.get('name')} | Year: {d.get('year_of_study')} | "
                    f"Courses: {', '.join(d.get('course_codes', []))} | "
                    f"Interests: {', '.join(d.get('subjects_of_interest', []))}")

        if dtype == "help":
            return data.get("text", "")

        if dtype == "error":
            return f"Error: {data.get('message', 'Unknown error')}"

        return data.get("message", "No data available.")

    def _fallback_response(self, intent: str, data: dict) -> str:
        """Rule-based response when Granite is not available (demo mode)."""
        dtype = data.get("type", "")

        if dtype == "help":
            return data["text"]

        if dtype == "error":
            return f"⚠️  {data['message']}"

        if dtype == "unknown":
            return f"🤖 {data['message']}"

        if dtype in ("book_list", "recommendations"):
            books = data.get("books", [])
            student = data.get("student", "")
            header = f"📚 Recommendations for {student}:" if student else "📚 Books found:"
            if not books:
                return f"{header}\n  No books found matching your query."
            lines = [header]
            for b in books[:5]:
                avail = "✅" if b.get("is_available") else "❌"
                lines.append(f"  {avail} [{b['book_id']}] {b['title']}  —  {b['author']}  ({b['edition']} ed., {b['year']})")
                lines.append(f"     {b['description']}")
            return "\n".join(lines)

        if dtype in ("available_list", "high_demand"):
            books = data.get("books", [])
            label = "High Demand Books" if dtype == "high_demand" else "Available Books"
            if not books:
                return f"📖 {label}: None found."
            lines = [f"📖 {label}:"]
            for b in books[:8]:
                avail = f"{b['available_copies']}/{b['total_copies']} copies"
                lines.append(f"  [{b['book_id']}] {b['title']}  —  {b['author']}  ({avail})")
            return "\n".join(lines)

        if dtype == "availability":
            d = data.get("data", {})
            icon = "✅" if d.get("status") == "Available" else "❌"
            return f"{icon} {d.get('message', 'No info.')}"

        if dtype == "checkout":
            d = data.get("data", {})
            icon = "✅" if d.get("success") else "❌"
            msg = f"{icon} {d.get('message', '')}"
            if d.get("due_date"):
                msg += f"\n   📅 Due: {d['due_date']}"
            return msg

        if dtype in ("return", "waitlist_join", "waitlist_leave"):
            d = data.get("data", {})
            icon = "✅" if d.get("success") else "❌"
            msg = f"{icon} {d.get('message', '')}"
            if d.get("notification"):
                msg += f"\n   🔔 {d['notification']}"
            return msg

        if dtype == "profile":
            d = data.get("data", {})
            lines = [
                f"👤 Student Profile — {d.get('name')} ({d.get('student_id')})",
                f"   Year of Study : {d.get('year_of_study')}",
                f"   Enrolled      : {', '.join(d.get('course_codes', []))}",
                f"   Interests     : {', '.join(d.get('subjects_of_interest', []))}",
                f"   Checked Out   : {', '.join(d.get('checked_out_books', [])) or 'None'}",
            ]
            return "\n".join(lines)

        return "🤖 I processed your request but have no further details to show."
