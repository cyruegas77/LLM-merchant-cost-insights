"""Run one live question through the OpenAI, LangChain, and Snowflake loop."""

import argparse
import json
from typing import Any

from merchant_cost_insights.agents.langchain_agent import build_agent


DEFAULT_QUESTION = (
    "What are the overall transaction count and simulated cost ratio? "
    "Explain what the ratio means."
)


def _message_text(content: Any) -> str:
    """Render either plain text or structured message content for the console."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_blocks = [
            block["text"]
            for block in content
            if isinstance(block, dict)
            and block.get("type") == "text"
            and isinstance(block.get("text"), str)
        ]
        if text_blocks:
            return "\n".join(text_blocks)

    return json.dumps(content, indent=2, default=str)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--question",
        default=DEFAULT_QUESTION,
        help="Question to send to the merchant-cost agent.",
    )
    args = parser.parse_args()

    agent = build_agent()
    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": args.question,
                }
            ]
        }
    )

    final_message = result["messages"][-1]
    print(_message_text(final_message.content))


if __name__ == "__main__":
    main()
