from pathlib import Path

import pandas as pd

from data_loader import load_feature_grid


BASE_DIR = Path(__file__).resolve().parent
LABEL_PATH = (
    BASE_DIR.parent
    / "06_Labels"
    / "balaghat_mt4_verified_positive_points.csv"
)
DEMO_LABEL_PATH = (
    BASE_DIR.parent
    / "06_Labels"
    / "demo"
    / "balaghat_mt4_synthetic_demo_labels.csv"
)


def load_verified_labels() -> pd.DataFrame:
    if not LABEL_PATH.exists():
        raise FileNotFoundError(
            f"Label file not found: {LABEL_PATH}"
        )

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


def load_demo_labels() -> pd.DataFrame:
    """Loads synthetic labels for software/integration demonstration only."""
    if not DEMO_LABEL_PATH.exists():
        raise FileNotFoundError(
            f"Demo label file not found: {DEMO_LABEL_PATH}"
        )

    labels = pd.read_csv(DEMO_LABEL_PATH)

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
            f"Demo label file is missing required columns: {sorted(missing)}"
        )

    if not (labels["label_status"] == "SYNTHETIC_DEMO").all():
        raise ValueError("All demo labels must have label_status='SYNTHETIC_DEMO'")

    return labels


def load_labels(mode: str = "real") -> pd.DataFrame:
    if mode == "real":
        return load_verified_labels()
    elif mode == "demo":
        return load_demo_labels()
    else:
        raise ValueError(f"Invalid mode '{mode}'. Must be 'real' or 'demo'.")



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
    mode: str = "real",
) -> None:
    positive_count = int(
        (training_labels["label"] == 1).sum()
    )
    negative_count = int(
        (training_labels["label"] == 0).sum()
    )

    print("MT4 TRAINING GATE")
    print("-----------------")
    if mode == "demo":
        print("[DEMO MODE - SYNTHETIC DEVELOPMENT DATA ONLY]")
        print(f"Synthetic in-grid positive proxies: {positive_count}")
        print(f"Synthetic in-grid negative proxies: {negative_count}")
    else:
        print(f"Verified in-grid positives: {positive_count}")
        print(f"Verified negatives: {negative_count}")

    if positive_count == 0 or negative_count == 0:
        print("Training status: BLOCKED")
        print("Reason: insufficient ground truth")
        raise RuntimeError(
            "MT4 training blocked: both verified positive "
            "and negative in-grid labels are required."
        )

    if mode == "demo":
        print("Training status: READY (DEMO MODE)")
    else:
        print("Training status: READY")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="MT4 Prospectivity Training Gate")
    parser.add_argument(
        "--mode",
        choices=["real", "demo"],
        default="real",
        help="Training mode: 'real' (production, default) or 'demo' (synthetic software development)",
    )
    args = parser.parse_args()

    grid = load_feature_grid()
    labels = load_labels(mode=args.mode)

    training_labels = prepare_training_labels(
        grid,
        labels,
    )

    print(f"Grid cells: {len(grid)}")
    print(f"Mode: {args.mode.upper()}")

    try:
        check_training_gate(training_labels, mode=args.mode)
    except RuntimeError as exc:
        print("Pipeline status: BLOCKED")
        print(f"Reason: {exc}")
        return


if __name__ == "__main__":
    main()