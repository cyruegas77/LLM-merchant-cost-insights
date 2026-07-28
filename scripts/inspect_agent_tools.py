"""Print the exact analytics tool metadata that a model will receive."""

import json

from merchant_cost_insights.agents.tools import ANALYTICS_TOOLS


def main() -> None:
    for analytics_tool in ANALYTICS_TOOLS:
        print(f"\nTool: {analytics_tool.name}")
        print(f"Description:\n{analytics_tool.description}")
        print("Input schema:")
        print(
            json.dumps(
                analytics_tool.args_schema.model_json_schema(),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
