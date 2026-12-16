
import sys
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.context_builder import (
    build_customer_context
)

def main():
    ticket_id = 1

    print(f"\nBuilding context for ticket ID: {ticket_id}")

    context = build_customer_context(ticket_id)

    if context is None:
        print("Ticket not found.")
        return

    print("\nCUSTOMER AND ORDER CONTEXT\n")

    print(
        json.dumps(
            context,
            indent=4,
            ensure_ascii=False
        )
    )

if __name__ == "__main__":
    main()