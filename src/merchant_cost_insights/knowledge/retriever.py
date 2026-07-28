"""Semantic retrieval over the approved project knowledge index."""

import os
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv
from langchain_core.documents import Document

from merchant_cost_insights.knowledge.index import open_knowledge_index


DEFAULT_TOP_K = 4
MAX_TOP_K = 8


@lru_cache(maxsize=1)
def get_knowledge_index():
    """Open one reusable Chroma client for the current process."""

    load_dotenv()
    return open_knowledge_index()


def retrieve_knowledge(
    query: str,
    *,
    top_k: int | None = None,
    vector_store: Any | None = None,
) -> list[Document]:
    """Return the most semantically relevant approved documentation chunks."""

    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Knowledge query must not be empty.")

    selected_top_k = (
        int(os.getenv("RAG_TOP_K", DEFAULT_TOP_K))
        if top_k is None
        else top_k
    )
    if (
        isinstance(selected_top_k, bool)
        or not isinstance(selected_top_k, int)
        or not 1 <= selected_top_k <= MAX_TOP_K
    ):
        raise ValueError(f"top_k must be from 1 through {MAX_TOP_K}.")

    store = vector_store or get_knowledge_index()
    return store.similarity_search(cleaned_query, k=selected_top_k)


def format_retrieved_documents(
    documents: list[Document],
) -> list[dict[str, str]]:
    """Return model-readable passages with explicit citation metadata."""

    return [
        {
            "source": str(document.metadata["source"]),
            "section": str(document.metadata["section"]),
            "content": document.page_content,
        }
        for document in documents
    ]
