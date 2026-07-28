"""Offline tests for the LangChain project-knowledge tool."""

import unittest
from unittest.mock import patch

from langchain_core.documents import Document

from merchant_cost_insights.knowledge import tools


class KnowledgeToolTests(unittest.TestCase):
    def test_tool_exposes_one_required_query_argument(self):
        schema = tools.search_project_knowledge.args_schema.model_json_schema()

        self.assertEqual(set(schema["properties"]), {"query"})
        self.assertIn("query", schema["required"])

    @patch("merchant_cost_insights.knowledge.tools.retrieve_knowledge")
    def test_tool_returns_passages_with_citations(self, mock_retrieve):
        mock_retrieve.return_value = [
            Document(
                page_content="Definition",
                metadata={
                    "source": "docs/kpi_definitions.md",
                    "section": "Derived KPIs",
                },
            )
        ]

        result = tools.search_project_knowledge.invoke(
            {"query": "What is the ratio?"}
        )

        self.assertEqual(result[0]["source"], "docs/kpi_definitions.md")
        self.assertEqual(result[0]["section"], "Derived KPIs")
        mock_retrieve.assert_called_once_with("What is the ratio?")

    def test_description_separates_docs_from_live_metrics(self):
        description = tools.search_project_knowledge.description

        self.assertIn("metric definitions", description)
        self.assertIn("Do not use it to answer current portfolio", description)


if __name__ == "__main__":
    unittest.main()
