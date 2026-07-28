"""Run the synthetic routing experiment and upload results to LangSmith."""

from dotenv import load_dotenv
from langsmith import Client

from merchant_cost_insights.agents.langchain_agent import DEFAULT_MODEL
from merchant_cost_insights.evaluation.routing import (
    DATASET_NAME,
    answer_correctness_evaluator,
    required_terms_evaluator,
    run_routing_target,
    tool_selection_evaluator,
)


def main() -> None:
    load_dotenv()
    client = Client()
    results = client.evaluate(
        run_routing_target,
        data=DATASET_NAME,
        evaluators=[
            tool_selection_evaluator,
            required_terms_evaluator,
            answer_correctness_evaluator,
        ],
        experiment_prefix="merchant-cost-routing",
        description=(
            "Synthetic routing and guardrail baseline; no production "
            "Snowflake values."
        ),
        metadata={
            "model": DEFAULT_MODEL,
            "tool_data": "synthetic",
            "evaluation_type": "offline",
        },
        max_concurrency=1,
    )

    print(results)


if __name__ == "__main__":
    main()
