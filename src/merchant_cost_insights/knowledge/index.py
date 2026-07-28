"""Build and open the persistent Chroma knowledge index."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb
from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

from merchant_cost_insights.knowledge.corpus import (
    document_ids,
    load_knowledge_documents,
)


PROJECT_ROOT = Path(__file__).resolve().parents[3]
COLLECTION_NAME = "merchant_cost_project_knowledge_v1"
DEFAULT_EMBEDDING_MODEL = "text-embedding-3-small"


@dataclass(frozen=True)
class KnowledgeIndexSummary:
    """Safe metadata describing one completed index build."""

    collection_name: str
    document_count: int
    embedding_model: str
    persist_directory: Path


def resolve_persist_directory(
    project_root: Path = PROJECT_ROOT,
) -> Path:
    """Resolve the configured vector database directory under the project."""

    configured = Path(
        os.getenv("RAG_PERSIST_DIRECTORY", "data/vector_store")
    )
    if configured.is_absolute():
        return configured
    return project_root / configured


def create_embeddings() -> OpenAIEmbeddings:
    """Create the embedding client from environment configuration."""

    return OpenAIEmbeddings(
        model=os.getenv(
            "OPENAI_EMBEDDING_MODEL",
            DEFAULT_EMBEDDING_MODEL,
        )
    )


def build_knowledge_index(
    *,
    project_root: Path = PROJECT_ROOT,
    persist_directory: Path | None = None,
    embeddings: Any | None = None,
) -> KnowledgeIndexSummary:
    """Rebuild the approved collection so stale chunks cannot survive."""

    documents = load_knowledge_documents(project_root)
    destination = persist_directory or resolve_persist_directory(project_root)
    destination.mkdir(parents=True, exist_ok=True)

    embedding_function = embeddings or create_embeddings()
    client = chromadb.PersistentClient(path=destination)
    existing_names = {collection.name for collection in client.list_collections()}
    if COLLECTION_NAME in existing_names:
        client.delete_collection(COLLECTION_NAME)

    vector_store = Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_function,
    )
    vector_store.add_documents(
        documents=documents,
        ids=document_ids(documents),
    )

    embedding_model = getattr(
        embedding_function,
        "model",
        type(embedding_function).__name__,
    )
    return KnowledgeIndexSummary(
        collection_name=COLLECTION_NAME,
        document_count=client.get_collection(COLLECTION_NAME).count(),
        embedding_model=str(embedding_model),
        persist_directory=destination,
    )


def open_knowledge_index(
    *,
    project_root: Path = PROJECT_ROOT,
    persist_directory: Path | None = None,
    embeddings: Any | None = None,
) -> Chroma:
    """Open the existing persistent collection for semantic retrieval."""

    destination = persist_directory or resolve_persist_directory(project_root)
    client = chromadb.PersistentClient(path=destination)
    existing_names = {collection.name for collection in client.list_collections()}
    if COLLECTION_NAME not in existing_names:
        raise RuntimeError(
            "Knowledge index is missing. Run scripts/build_knowledge_index.py."
        )

    return Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings or create_embeddings(),
        create_collection_if_not_exists=False,
    )
