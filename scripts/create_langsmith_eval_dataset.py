"""Create the versioned synthetic routing dataset in LangSmith."""

from dotenv import load_dotenv
from langsmith import Client

from merchant_cost_insights.evaluation.routing import (
    DATASET_DESCRIPTION,
    DATASET_NAME,
    EVALUATION_EXAMPLES,
)


def main() -> None:
    load_dotenv()
    client = Client()

    matching_datasets = list(client.list_datasets(dataset_name=DATASET_NAME))
    if matching_datasets:
        examples = list(client.list_examples(dataset_name=DATASET_NAME))
        print(
            f"Dataset {DATASET_NAME!r} already exists with "
            f"{len(examples)} examples."
        )
        return

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description=DATASET_DESCRIPTION,
    )
    client.create_examples(
        dataset_id=dataset.id,
        examples=EVALUATION_EXAMPLES,
    )

    print(
        f"Created dataset {dataset.name!r} with "
        f"{len(EVALUATION_EXAMPLES)} examples."
    )


if __name__ == "__main__":
    main()
