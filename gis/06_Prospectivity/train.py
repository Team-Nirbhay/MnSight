from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
GRID_PATH = (
    BASE_DIR.parent
    / "07_Grid"
    / "balaghat_ml_feature_grid_100m.csv"
)
LABEL_PATH = (
    BASE_DIR.parent
    / "06_Labels"
    / "balaghat_mt4_verified_positive_points.csv"
)


def load_grid() -> pd.DataFrame:
    if not GRID_PATH.exists():
        raise FileNotFoundError(f"Grid not found: {GRID_PATH}")

    grid = pd.read_csv(GRID_PATH)

    if grid.empty:
        raise ValueError("Feature grid is empty.")

    if grid["grid_id"].duplicated().any():
        raise ValueError("Feature grid contains duplicate grid IDs.")

    return grid


def load_verified_labels() -> pd.DataFrame:
    if not LABEL_PATH.exists():
        raise FileNotFoundError(f"Label file not found: {LABEL_PATH}")

    labels = pd.read_csv(LABEL_PATH)

    required_columns = {
        "record_id",
        "label",
        "label_status",
        "in_current_grid",
        "grid_cell_id",
    }

    missing = required_columns - set(labels.columns)

    if missing:
        raise ValueError(
            f"Label file is missing required columns: {sorted(missing)}"
        )

    return labels


def prepare_training_labels(
    grid: pd.DataFrame,
    labels: pd.DataFrame,
) -> pd.DataFrame:
    in_grid = labels[
        labels["in_current_grid"].astype(str).str.lower() == "true"
    ].copy()

    if in_grid.empty:
        return pd.DataFrame(
            columns=["grid_id", "label"]
        )

    training_labels = in_grid[
        ["grid_cell_id", "label"]
    ].rename(
        columns={"grid_cell_id": "grid_id"}
    )

    valid_grid_ids = set(grid["grid_id"])

    unknown_ids = set(training_labels["grid_id"]) - valid_grid_ids

    if unknown_ids:
        raise ValueError(
            "Labels reference grid cells that do not exist: "
            f"{sorted(unknown_ids)}"
        )

    return training_labels


def check_training_gate(
    training_labels: pd.DataFrame,
) -> None:
    positive_count = int(
        (training_labels["label"] == 1).sum()
    )
    negative_count = int(
        (training_labels["label"] == 0).sum()
    )

    print("MT4 TRAINING GATE")
    print("-----------------")
    print(f"Verified in-grid positives: {positive_count}")
    print(f"Verified negatives: {negative_count}")

    if positive_count == 0 or negative_count == 0:
        print("Training status: BLOCKED")
        print("Reason: insufficient ground truth")
        raise RuntimeError(
            "MT4 training blocked: both verified positive "
            "and negative in-grid labels are required."
        )

    print("Training status: READY")


def main() -> None:
    grid = load_grid()
    labels = load_verified_labels()

    training_labels = prepare_training_labels(
        grid,
        labels,
    )

    print(f"Grid cells: {len(grid)}")

    check_training_gate(training_labels)


if __name__ == "__main__":
    main()