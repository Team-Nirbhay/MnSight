import argparse
from pathlib import Path
import sys

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import pandas as pd

from data_loader import get_feature_matrix, load_feature_grid
from model import ProspectivityModel, save_model, train_random_forest
from predict import predict_prospectivity
from train import (
    check_training_gate,
    load_demo_labels,
    load_labels,
    load_verified_labels,
    prepare_training_labels,
)

OUTPUT_PATH = BASE_DIR / "prospectivity_predictions.csv"
DEMO_OUTPUT_PATH = BASE_DIR / "prospectivity_demo_predictions.csv"
DEMO_MODEL_PATH = PROJECT_ROOT / "models" / "prospectivity" / "mt4_rf_demo.joblib"



def build_training_data(grid, training_labels):
    merged = grid.merge(
        training_labels,
        on="grid_id",
        how="inner",
        validate="one_to_one",
    )

    if merged.empty:
        raise RuntimeError("No training rows remain after joining labels to the feature grid.")

    X = get_feature_matrix(merged)
    y = merged["label"]

    return X, y


def save_predictions(predictions, output_path=OUTPUT_PATH):
    rows = [
        {
            "record_id": prediction.record_id,
            "latitude": prediction.latitude,
            "longitude": prediction.longitude,
            "prospectivity_score": prediction.prospectivity_score,
            "prospectivity_class": (
                prediction.prospectivity_class.value
                if hasattr(prediction.prospectivity_class, "value")
                else str(prediction.prospectivity_class)
            ),
            "model_version": prediction.model_version,
            "schema_version": getattr(prediction, "schema_version", "1.0"),
        }
        for prediction in predictions
    ]

    pd.DataFrame(rows).to_csv(output_path, index=False)


def run_pipeline(mode: str = "real", output_path: Path = None, model_path: Path = None):
    print("MNSIGHT MT4 PROSPECTIVITY PIPELINE")
    print("----------------------------------")
    print(f"Execution mode: {mode.upper()}")

    grid = load_feature_grid()
    labels = load_labels(mode=mode)
    training_labels = prepare_training_labels(grid, labels)

    print(f"Feature grid cells: {len(grid)}")

    try:
        check_training_gate(training_labels, mode=mode)
    except RuntimeError as exc:
        print(f"Pipeline status: BLOCKED")
        print(f"Reason: {exc}")
        return False

    X, y = build_training_data(grid, training_labels)

    print(f"Training rows: {len(X)}")
    print("Training Random Forest...")

    model_version = "mt4-demo-rf-v1" if mode == "demo" else "mt4-rf-v1"
    model = train_random_forest(X, y, model_version=model_version)

    target_model_path = model_path or DEMO_MODEL_PATH
    save_model(model, target_model_path)
    print(f"Model saved to: {target_model_path}")
    print(f"Model version: {model.model_version}")

    prediction_features = get_feature_matrix(grid)

    predictions = predict_prospectivity(
        model=model,
        features=prediction_features,
        grid_ids=grid["grid_id"],
        latitudes=grid["centroid_lat"],
        longitudes=grid["centroid_lon"],
    )

    target_output_path = output_path or OUTPUT_PATH
    save_predictions(predictions, target_output_path)
    if mode == "demo" and target_output_path != DEMO_OUTPUT_PATH:
        save_predictions(predictions, DEMO_OUTPUT_PATH)

    print(f"Predictions generated: {len(predictions)}")
    print(f"Output: {target_output_path}")
    print("Pipeline status: PASS")

    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run MT4 prospectivity pipeline")
    parser.add_argument(
        "--mode",
        choices=["real", "demo"],
        default="real",
        help="Pipeline execution mode: 'real' (production default) or 'demo' (synthetic software development)",
    )
    args = parser.parse_args()
    run_pipeline(mode=args.mode)