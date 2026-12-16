
import sys
from pathlib import Path

from sentence_transformers import SentenceTransformer

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from backend.app.services.document_processor import process_all_policies
from backend.app.database.connection import SessionLocal
from backend.app.models.models import KnowledgeDocument


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def generate_embeddings(chunks):
    model = SentenceTransformer(MODEL_NAME)

    texts = [chunk["content"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        batch_size=16,
        show_progress_bar=True,
        normalize_embeddings=True
    )

    return embeddings


def store_documents(chunks, embeddings):
    db = SessionLocal()

    try:
        # Remove previously ingested policy chunks.
        # This makes re-running the ingestion script safe.
        db.query(KnowledgeDocument).filter(
            KnowledgeDocument.document_type == "policy"
        ).delete(synchronize_session=False)

        documents = []

        for chunk, embedding in zip(chunks, embeddings):
            document = KnowledgeDocument(
                document_title=chunk["document_title"],
                source=chunk["source"],
                document_type=chunk["document_type"],
                chunk_index=chunk["chunk_index"],
                content=chunk["content"],
                policy_id=chunk["policy_id"],
                version=chunk["version"],
                effective_date=chunk["effective_date"],
                section=chunk["section"],
                embedding=embedding.tolist()
            )

            documents.append(document)

        db.add_all(documents)
        db.commit()

        print(f"\nSuccessfully stored {len(documents)} policy chunks!")

    except Exception as error:
        db.rollback()
        print(f"\nStorage failed: {error}")
        raise

    finally:
        db.close()


def main():
    print("Processing policy documents...")

    chunks = process_all_policies()

    if not chunks:
        print("No policy chunks found.")
        return

    print(f"\nGenerating embeddings for {len(chunks)} chunks...")

    embeddings = generate_embeddings(chunks)

    print("\nEmbedding generation completed.")
    print("Embedding dimensions:", embeddings.shape)

    if embeddings.shape[1] != 384:
        raise ValueError("Expected 384-dimensional embeddings.")

    store_documents(chunks, embeddings)


if __name__ == "__main__":
    main()
