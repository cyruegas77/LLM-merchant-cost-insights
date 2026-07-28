"""Offline tests for the Streamlit-to-agent chat adapter."""

import unittest
from types import SimpleNamespace

from merchant_cost_insights.app.chat import (
    Citation,
    classify_provenance,
    extract_knowledge_citations,
    extract_tool_names,
    normalize_math_delimiters,
    render_message_content,
    run_chat_turn,
)


class FakeAgent:
    def __init__(self, result_messages):
        self.result_messages = result_messages
        self.received = None

    def invoke(self, payload):
        self.received = payload
        return {"messages": self.result_messages}


class ChatAdapterTests(unittest.TestCase):
    def test_run_chat_turn_passes_visible_history_to_agent(self):
        agent = FakeAgent([SimpleNamespace(content="Verified answer")])
        history = [{"role": "user", "content": "Show overall KPIs"}]

        result = run_chat_turn(agent, history)

        self.assertEqual(result.content, "Verified answer")
        self.assertEqual(result.citations, ())
        self.assertEqual(result.provenance, "Agent reasoning only")
        self.assertEqual(result.tools_used, ())
        self.assertEqual(agent.received, {"messages": history})

    def test_render_message_content_extracts_responses_api_text_blocks(self):
        content = [
            {"type": "reasoning", "summary": []},
            {"type": "text", "text": "First"},
            {"type": "text", "text": "Second"},
        ]

        self.assertEqual(render_message_content(content), "First\nSecond")

    def test_normalizes_latex_display_delimiters_for_streamlit(self):
        answer = (
            "The ratio is:\n"
            r"\["
            "\n"
            r"\frac{\sum cost}{\sum amount}"
            "\n"
            r"\]"
        )

        rendered = normalize_math_delimiters(answer)

        self.assertNotIn(r"\[", rendered)
        self.assertNotIn(r"\]", rendered)
        self.assertEqual(rendered.count("$$"), 2)
        self.assertIn(r"\frac{\sum cost}{\sum amount}", rendered)

    def test_extracts_and_deduplicates_structured_knowledge_citations(self):
        passages = [
            {
                "source": "docs/kpi_definitions.md",
                "section": "Derived KPIs",
                "content": "Definition",
            },
            {
                "source": "docs/kpi_definitions.md",
                "section": "Derived KPIs",
                "content": "More detail",
            },
        ]
        messages = [
            SimpleNamespace(
                type="tool",
                name="search_project_knowledge",
                content=passages,
            ),
            SimpleNamespace(content="Cited answer"),
        ]

        citations = extract_knowledge_citations(messages)

        self.assertEqual(
            citations,
            (
                Citation(
                    source="docs/kpi_definitions.md",
                    section="Derived KPIs",
                ),
            ),
        )

    def test_extracts_citations_from_serialized_tool_content(self):
        messages = [
            SimpleNamespace(
                type="tool",
                name="search_project_knowledge",
                content=(
                    '[{"source": "docs/schema_dictionary.md", '
                    '"section": "Core tables", "content": "Schema"}]'
                ),
            )
        ]

        citations = extract_knowledge_citations(messages)

        self.assertEqual(citations[0].section, "Core tables")

    def test_tool_names_are_unique_and_keep_execution_order(self):
        messages = [
            SimpleNamespace(type="tool", name="get_cost_summary"),
            SimpleNamespace(type="tool", name="search_project_knowledge"),
            SimpleNamespace(type="tool", name="get_cost_summary"),
            SimpleNamespace(type="ai", name="merchant_cost_insights_agent"),
        ]

        self.assertEqual(
            extract_tool_names(messages),
            ("get_cost_summary", "search_project_knowledge"),
        )

    def test_provenance_classifies_each_execution_path(self):
        self.assertEqual(
            classify_provenance(("search_project_knowledge",)),
            "Project documentation",
        )
        self.assertEqual(
            classify_provenance(("get_cost_summary",)),
            "Live analytics",
        )
        self.assertEqual(
            classify_provenance(
                ("search_project_knowledge", "get_cost_summary")
            ),
            "Documentation + live analytics",
        )
        self.assertEqual(
            classify_provenance(()),
            "Agent reasoning only",
        )


if __name__ == "__main__":
    unittest.main()
