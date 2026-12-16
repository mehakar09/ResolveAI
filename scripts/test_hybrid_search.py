
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.hybrid_search import hybrid_search


def main():

    questions = [
        "What is the return window under POL-001?",
        "My headphones arrived damaged. Can I get a replacement?",
        "How long does an approved refund take to reach my bank?",
        "Can I cancel an order after it has been dispatched?"
    ]

    for question in questions:

        print("\n" + "=" * 75)
        print("QUESTION:", question)
        print("=" * 75)

        results = hybrid_search(question, top_k=5)

        for index, result in enumerate(results, start=1):

            print(f"\nResult {index}")
            print("Policy:", result["policy_id"])
            print("Section:", result["section"])
            print("RRF Score:", result["rrf_score"])
            print("Content:", result["content"])


if __name__ == "__main__":
    main()
