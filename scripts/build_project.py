"""End-to-end build script for the Arcis assessment artefact."""

from src.data_simulation import create_dataset_file
from src.evaluate import generate_all_charts
from src.train_models import train_all_models


def main() -> None:
    create_dataset_file()
    train_all_models()
    outputs = generate_all_charts()
    for name, path in outputs.items():
        print(f"{name}: {path}")


if __name__ == "__main__":
    main()
