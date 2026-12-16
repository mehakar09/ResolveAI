
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.semantic_search import search_policies


def main():
    question = (
        "My headphones stopped working after delivery. "
        "Can I get a replacement or refund?"
    )

    print("\nCustomer question:")
    print(question)

    print("\nSearching ShopSphere policies...\n")

    results = search_policies(question, top_k=5)

    if not results:
        print("No matching policy chunks found.")
        return

    for index, result in enumerate(results, start=1):
        print("=" * 65)
        print(f"Result {index}")
        print(f"Policy: {result['policy_id']}")
        print(f"Title: {result['document_title']}")
        print(f"Section: {result['section']}")
        print(f"Similarity: {result['similarity_score']}")
        print("\nRetrieved content:")
        print(result["content"])
        print()


if __name__ == "__main__":
    main()
