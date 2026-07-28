"""Offline tests for the LangChain agent factory and runtime prompt."""

import unittest
from unittest.mock import MagicMock, patch

from merchant_cost_insights.agents import langchain_agent


class LangChainAgentTests(unittest.TestCase):
    @patch("merchant_cost_insights.agents.langchain_agent.create_agent")
    @patch("merchant_cost_insights.agents.langchain_agent.ChatOpenAI")
    def test_build_agent_uses_safe_model_defaults(
        self,
        mock_chat_openai,
        mock_create_agent,
    ):
        model = MagicMock()
        graph = MagicMock()
        mock_chat_openai.return_value = model
        mock_create_agent.return_value = graph

        result = langchain_agent.build_agent()

        self.assertIs(result, graph)
        mock_chat_openai.assert_called_once_with(
            model=langchain_agent.DEFAULT_MODEL,
            reasoning_effort="low",
            use_responses_api=True,
            timeout=60,
            max_retries=2,
        )
        mock_create_agent.assert_called_once_with(
            model=model,
            tools=langchain_agent.DEFAULT_TOOLS,
            system_prompt=langchain_agent.SYSTEM_PROMPT,
            name="merchant_cost_insights_agent",
        )

    @patch("merchant_cost_insights.agents.langchain_agent.create_agent")
    @patch("merchant_cost_insights.agents.langchain_agent.ChatOpenAI")
    def test_build_agent_accepts_an_injected_model(
        self,
        mock_chat_openai,
        mock_create_agent,
    ):
        supplied_model = MagicMock()

        langchain_agent.build_agent(model=supplied_model)

        mock_chat_openai.assert_not_called()
        self.assertIs(
            mock_create_agent.call_args.kwargs["model"],
            supplied_model,
        )

    @patch("merchant_cost_insights.agents.langchain_agent.create_agent")
    def test_build_agent_accepts_an_injected_tool_allowlist(
        self,
        mock_create_agent,
    ):
        supplied_model = MagicMock()
        supplied_tools = [MagicMock()]

        langchain_agent.build_agent(
            model=supplied_model,
            tools=supplied_tools,
        )

        self.assertEqual(
            mock_create_agent.call_args.kwargs["tools"],
            supplied_tools,
        )

    def test_system_prompt_contains_critical_boundaries(self):
        prompt = langchain_agent.SYSTEM_PROMPT

        self.assertIn("Use only the provided tools", prompt)
        self.assertIn("do not generate SQL", prompt)
        self.assertIn("not actual fees", prompt)
        self.assertIn("not a real payment-processing rate", prompt)
        self.assertIn("Do not invent real-world identities", prompt)
        self.assertIn("Never reveal credentials", prompt)
        self.assertIn("Use the project-knowledge tool", prompt)
        self.assertIn("Do not use retrieved documentation", prompt)
        self.assertIn("Format display formulas with `$$` delimiters", prompt)


if __name__ == "__main__":
    unittest.main()
