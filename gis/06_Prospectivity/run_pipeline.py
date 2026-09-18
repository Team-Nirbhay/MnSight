from pathlib import Path

import pandas as pd

from data_loader import get_feature_matrix, load_feature_grid
from model import train_random_forest
from predict import predict_prospectivity
from train import (
    check_training_gate,
    load_verified_labels,
    prepare_training_labels,
)


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_PATH = BASE_DIR / "prospectivity_predictions.csv"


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
            "grid_id": prediction.grid_id,
            "latitude": prediction.latitude,
            "longitude": prediction.longitude,
            "prospectivity_score": prediction.prospectivity_score,
            "prospectivity_class": prediction.prospectivity_class,
        }
        for prediction in predictions
    ]

    pd.DataFrame(rows).to_csv(output_path, index=False)


def run_pipeline():
    print("MNSIGHT MT4 PROSPECTIVITY PIPELINE")
    print("----------------------------------")

    grid = load_feature_grid()
    labels = load_verified_labels()
    training_labels = prepare_training_labels(grid, labels)

    print(f"Feature grid cells: {len(grid)}")

    try:
        check_training_gate(training_labels)
    except RuntimeError as exc:
        print(f"Pipeline status: BLOCKED")
        print(f"Reason: {exc}")
        return False

    X, y = build_training_data(grid, training_labels)

    print(f"Training rows: {len(X)}")
    print("Training Random Forest...")

    model = train_random_forest(X, y)

    print(f"Model version: {model.model_version}")

    prediction_features = get_feature_matrix(grid)

    predictions = predict_prospectivity(
        model=model,
        features=prediction_features,
        grid_ids=grid["grid_id"],
        latitudes=grid["centroid_lat"],
        longitudes=grid["centroid_lon"],
    )

    save_predictions(predictions)

    print(f"Predictions generated: {len(predictions)}")
    print(f"Output: {OUTPUT_PATH}")
    print("Pipeline status: PASS")

    return True


if __name__ == "__main__":
    run_pipeline()