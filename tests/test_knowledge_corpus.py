"""Offline tests for the approved RAG knowledge corpus."""

import tempfile
import unittest
from pathlib import Path

from merchant_cost_insights.knowledge.corpus import (
    APPROVED_KNOWLEDGE_FILES,
    document_ids,
    load_knowledge_documents,
    split_markdown_document,
)


class KnowledgeCorpusTests(unittest.TestCase):
    def test_split_markdown_preserves_source_and_heading_path(self):
        documents = split_markdown_document(
            "# Guide\n\nIntro\n\n## Metrics\n\nRatio definition",
            "docs/guide.md",
        )

        self.assertEqual(len(documents), 2)
        self.assertEqual(documents[1].metadata["source"], "docs/guide.md")
        self.assertEqual(
            documents[1].metadata["section"],
            "Guide > Metrics",
        )
        self.assertIn("Ratio definition", documents[1].page_content)

    def test_loader_reads_only_the_approved_allowlist(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            project_root = Path(temporary_directory)
            for relative_path in APPROVED_KNOWLEDGE_FILES:
                target = project_root / relative_path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(
                    f"# {relative_path.stem}\n\nApproved content",
                    encoding="utf-8",
                )

            unapproved = project_root / "docs/secret_notes.md"
            unapproved.write_text("# Do not index", encoding="utf-8")

            documents = load_knowledge_documents(project_root)
            sources = {document.metadata["source"] for document in documents}

            self.assertEqual(
                sources,
                {path.as_posix() for path in APPROVED_KNOWLEDGE_FILES},
            )
            self.assertNotIn("docs/secret_notes.md", sources)

    def test_document_ids_are_deterministic_and_unique(self):
        documents = split_markdown_document(
            "# Guide\n\nIntro\n\n## Metrics\n\nRatio definition",
            "docs/guide.md",
        )

        first_ids = document_ids(documents)
        second_ids = document_ids(documents)

        self.assertEqual(first_ids, second_ids)
        self.assertEqual(len(first_ids), len(set(first_ids)))


if __name__ == "__main__":
    unittest.main()
