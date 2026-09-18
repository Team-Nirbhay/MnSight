import sys
from pathlib import Path

import pandas as pd
import pytest

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_DIR.parents[1]
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(PROJECT_ROOT))

from model import train_random_forest
from predict import classify_prospectivity, predict_prospectivity
from shared.mnsight_io.schemas.prospectivity import ProspectivityClass

FEATURES = [
    "elevation_m",
    "slope_deg",
    "aspect_deg",
    "tpi",
    "ndvi",
    "ndwi",
    "iron_oxide_ratio_b04_b02",
    "clay_hydroxyl_ratio_b11_b12",
    "ferrous_proxy_b12_b08",
    "soil_moisture_m3m3",
]


def make_training_data():
    X = pd.DataFrame(
        [
            [300, 1, 120, -0.1, 0.50, -0.40, 1.30, 1.40, 0.60, 0.36],
            [305, 2, 150, 0.1, 0.45, -0.35, 1.40, 1.50, 0.65, 0.36],
            [310, 3, 180, 0.2, 0.55, -0.30, 1.50, 1.60, 0.70, 0.36],
            [320, 4, 200, 0.3, 0.60, -0.20, 1.60, 1.70, 0.80, 0.36],
            [299, 0.8, 90, -0.2, 0.30, -0.50, 1.10, 1.20, 0.50, 0.36],
            [302, 1.2, 100, -0.1, 0.35, -0.45, 1.20, 1.30, 0.55, 0.36],
        ],
        columns=FEATURES,
    )

    y = pd.Series([1, 1, 1, 0, 0, 0])

    return X, y


def test_low_classification():
    assert classify_prospectivity(0) == ProspectivityClass.LOW
    assert classify_prospectivity(20) == ProspectivityClass.LOW


def test_medium_classification():
    assert classify_prospectivity(33.33) == ProspectivityClass.MEDIUM
    assert classify_prospectivity(50) == ProspectivityClass.MEDIUM


def test_high_classification():
    assert classify_prospectivity(66.67) == ProspectivityClass.HIGH
    assert classify_prospectivity(100) == ProspectivityClass.HIGH


def test_invalid_score_is_rejected():
    with pytest.raises(ValueError):
        classify_prospectivity(-1)

    with pytest.raises(ValueError):
        classify_prospectivity(101)


def test_predictions_have_valid_output():
    X, y = make_training_data()
    trained_model = train_random_forest(X, y)

    predictions = predict_prospectivity(
        trained_model,
        X,
        pd.Series(
            ["CELL_0001", "CELL_0002", "CELL_0003",
             "CELL_0004", "CELL_0005", "CELL_0006"]
        ),
        pd.Series([21.82] * 6),
        pd.Series([80.22] * 6),
    )

    assert len(predictions) == 6

    for prediction in predictions:
        assert 0 <= prediction.prospectivity_score <= 100
        assert prediction.prospectivity_class in {
            ProspectivityClass.LOW,
            ProspectivityClass.MEDIUM,
            ProspectivityClass.HIGH,
        }
        assert prediction.record_id.startswith("CELL_")
        assert prediction.model_version == "mt4-v1.0.0"


def test_prediction_metadata_length_mismatch_is_rejected():
    X, y = make_training_data()
    trained_model = train_random_forest(X, y)

    with pytest.raises(
        ValueError,
        match="same number of rows",
    ):
        predict_prospectivity(
            trained_model,
            X,
            pd.Series(["CELL_0001"]),
            pd.Series([21.82]),
            pd.Series([80.22]),
        )