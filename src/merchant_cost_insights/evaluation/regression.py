"""Deterministic pass/fail policy for LangSmith experiment results."""

from dataclasses import dataclass
from typing import Any, Iterable


REQUIRED_METRICS = (
    "tool_selection",
    "required_terms_v3",
    "answer_correctness_v2",
)


@dataclass(frozen=True)
class RegressionSummary:
    """Release-gate summary derived from one completed experiment."""

    total_cases: int
    expected_cases: int
    runtime_errors: int
    passed_by_metric: dict[str, int]

    @property
    def passed(self) -> bool:
        return (
            self.total_cases == self.expected_cases
            and self.runtime_errors == 0
            and all(
                passed == self.expected_cases
                for passed in self.passed_by_metric.values()
            )
        )


def _field(value: Any, name: str) -> Any:
    """Read a field from either a LangSmith model or a test dictionary."""

    if isinstance(value, dict):
        return value.get(name)
    return getattr(value, name, None)


def summarize_experiment_rows(
    rows: Iterable[dict[str, Any]],
    *,
    expected_cases: int,
    required_metrics: tuple[str, ...] = REQUIRED_METRICS,
) -> RegressionSummary:
    """Summarize rows, treating missing or non-perfect scores as failures."""

    materialized_rows = list(rows)
    passed_by_metric = {metric: 0 for metric in required_metrics}
    runtime_errors = 0

    for row in materialized_rows:
        run = row["run"]
        if _field(run, "error"):
            runtime_errors += 1

        evaluation_results = row["evaluation_results"]
        score_results = _field(evaluation_results, "results") or []
        scores = {
            _field(result, "key"): _field(result, "score")
            for result in score_results
        }

        for metric in required_metrics:
            if scores.get(metric) == 1:
                passed_by_metric[metric] += 1

    return RegressionSummary(
        total_cases=len(materialized_rows),
        expected_cases=expected_cases,
        runtime_errors=runtime_errors,
        passed_by_metric=passed_by_metric,
    )
