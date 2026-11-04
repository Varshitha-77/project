"""
main.py — Entry point for the Library AI Agent CLI.
Run this file to start an interactive session with the agent.
"""

import sys
import io

# Ensure UTF-8 output on Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
else:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

from agent import LibraryAIAgent


BANNER = """
╔══════════════════════════════════════════════════════════╗
║          📚  Library AI Agent  (IBM Granite)  📚         ║
║     Powered by IBM watsonx.ai — IBM Cloud Lite           ║
╚══════════════════════════════════════════════════════════╝

Type your query or 'help' to see all commands.
Type 'exit' or 'quit' to leave.
Type 'switch <student_id>' to change the active student session.
"""


def print_separator():
    print("\n" + "─" * 60 + "\n")


def main():
    print(BANNER)

    # Initialise agent (loads IBM Granite if credentials are present)
    agent = LibraryAIAgent()

    # Default active student session (can be changed at runtime)
    active_student_id = "S001"
    print(f"[Session] Active student: {active_student_id}  "
          f"(type 'switch <id>' to change, e.g. 'switch S002')\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n[Agent] Session ended. Goodbye!")
            sys.exit(0)

        if not user_input:
            continue

        # Exit commands
        if user_input.lower() in ("exit", "quit", "bye"):
            print("[Agent] Goodbye! Happy studying! 📖")
            break

        # Switch active student session
        if user_input.lower().startswith("switch "):
            parts = user_input.split()
            if len(parts) == 2:
                active_student_id = parts[1].upper()
                print(f"[Session] Switched to student: {active_student_id}\n")
            else:
                print("Usage: switch <student_id>  e.g.  switch S003\n")
            continue

        # Process query through agent
        response = agent.chat(user_input, active_student_id=active_student_id)
        print_separator()
        print(f"Agent:\n{response}")
        print_separator()


if __name__ == "__main__":
    main()
