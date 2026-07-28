"""Build the local Chroma index from approved project documentation."""

from dotenv import load_dotenv

from merchant_cost_insights.knowledge.index import build_knowledge_index


def main() -> None:
    load_dotenv()
    summary = build_knowledge_index()
    print(f"Collection: {summary.collection_name}")
    print(f"Chunks indexed: {summary.document_count}")
    print(f"Embedding model: {summary.embedding_model}")
    print(f"Persisted at: {summary.persist_directory}")


if __name__ == "__main__":
    main()
