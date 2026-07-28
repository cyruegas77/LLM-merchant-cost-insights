"""Run the synthetic agent regression suite and enforce release thresholds."""

import sys

from dotenv import load_dotenv
from langsmith import Client

from merchant_cost_insights.agents.langchain_agent import DEFAULT_MODEL
from merchant_cost_insights.evaluation.regression import (
    REQUIRED_METRICS,
    summarize_experiment_rows,
)
from merchant_cost_insights.evaluation.routing import (
    DATASET_NAME,
    EVALUATION_EXAMPLES,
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
        experiment_prefix="merchant-cost-regression",
        description=(
            "Release-gate regression using synthetic tool data; no production "
            "Snowflake values."
        ),
        metadata={
            "model": DEFAULT_MODEL,
            "tool_data": "synthetic",
            "evaluation_type": "release_gate",
        },
        max_concurrency=1,
    )

    rows = list(results)
    summary = summarize_experiment_rows(
        rows,
        expected_cases=len(EVALUATION_EXAMPLES),
    )

    print(f"Experiment: {results.experiment_name}")
    print(f"Results: {results.url}")
    print(
        f"Cases: {summary.total_cases}/{summary.expected_cases}; "
        f"runtime errors: {summary.runtime_errors}"
    )
    for metric in REQUIRED_METRICS:
        print(
            f"{metric}: "
            f"{summary.passed_by_metric[metric]}/{summary.expected_cases}"
        )

    if not summary.passed:
        print("REGRESSION GATE: FAILED")
        sys.exit(1)

    print("REGRESSION GATE: PASSED")


if __name__ == "__main__":
    main()
