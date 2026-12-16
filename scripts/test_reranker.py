
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.reranker import rerank_results

def main():

    questions = [
        "My headphones arrived damaged. Can I get a replacement?",
        "How many days does a customer have to return a product?",
        "How long does an approved refund take to reach the bank?",
        "Can an order be cancelled after dispatch?"
    ]

    for question in questions:

        print("\n" + "=" * 75)
        print("CUSTOMER QUESTION:", question)
        print("=" * 75)

        results = rerank_results(question, top_k=5)

        for index, result in enumerate(results, start=1):

            print(f"\nResult {index}")
            print("Policy:", result["policy_id"])
            print("Section:", result["section"])
            print(
                "Reranker score:",
                round(result["reranker_score"], 4)
            )
            print("Content:", result["content"])

if __name__ == "__main__":
    main()