"""Offline tests for semantic retrieval boundaries and formatting."""

import unittest

from langchain_core.documents import Document

from merchant_cost_insights.knowledge.retriever import (
    format_retrieved_documents,
    retrieve_knowledge,
)


class FakeVectorStore:
    def __init__(self, documents):
        self.documents = documents
        self.query = None
        self.k = None

    def similarity_search(self, query, k):
        self.query = query
        self.k = k
        return self.documents[:k]


class KnowledgeRetrieverTests(unittest.TestCase):
    def test_retrieval_validates_and_passes_query_and_limit(self):
        expected = [
            Document(
                page_content="Definition",
                metadata={"source": "docs/kpi.md", "section": "Metrics"},
            )
        ]
        store = FakeVectorStore(expected)

        result = retrieve_knowledge(
            "  What is the ratio?  ",
            top_k=3,
            vector_store=store,
        )

        self.assertEqual(result, expected)
        self.assertEqual(store.query, "What is the ratio?")
        self.assertEqual(store.k, 3)

    def test_retrieval_rejects_empty_query_and_invalid_limit(self):
        store = FakeVectorStore([])

        with self.assertRaises(ValueError):
            retrieve_knowledge(" ", vector_store=store)
        with self.assertRaises(ValueError):
            retrieve_knowledge("definition", top_k=9, vector_store=store)

    def test_formatter_preserves_citation_metadata(self):
        documents = [
            Document(
                page_content="Definition",
                metadata={
                    "source": "docs/kpi_definitions.md",
                    "section": "Derived KPIs",
                },
            )
        ]

        self.assertEqual(
            format_retrieved_documents(documents),
            [
                {
                    "source": "docs/kpi_definitions.md",
                    "section": "Derived KPIs",
                    "content": "Definition",
                }
            ],
        )


if __name__ == "__main__":
    unittest.main()
