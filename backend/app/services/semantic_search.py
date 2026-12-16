
from sentence_transformers import SentenceTransformer

from backend.app.database.connection import SessionLocal
from backend.app.models.models import KnowledgeDocument


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model once, rather than reloading it for every question.
model = SentenceTransformer(MODEL_NAME)


def search_policies(question: str, top_k: int = 5):
    """
    Convert a question into an embedding and retrieve
    the closest policy chunks using cosine distance.
    """

    if not question or not question.strip():
        raise ValueError("Search question cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    query_embedding = model.encode(
        question,
        normalize_embeddings=True
    ).tolist()

    db = SessionLocal()

    try:
        distance = KnowledgeDocument.embedding.cosine_distance(
            query_embedding
        )

        results = (
            db.query(KnowledgeDocument, distance.label("distance"))
            .filter(
                KnowledgeDocument.document_type == "policy",
                KnowledgeDocument.embedding.isnot(None)
            )
            .order_by(distance)
            .limit(top_k)
            .all()
        )

        search_results = []

        for document, distance_value in results:
            search_results.append({
                "document_title": document.document_title,
                "source": document.source,
                "policy_id": document.policy_id,
                "section": document.section,
                "content": document.content,
                "similarity_score": round(
                    1 - float(distance_value), 4
                )
            })

        return search_results

    finally:
        db.close()
