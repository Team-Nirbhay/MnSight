import sys
from pathlib import Path

import pandas as pd
import pytest

MODULE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE_DIR))

from model import train_random_forest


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


def make_synthetic_training_data():
    X = pd.DataFrame(
        [
            [300.0, 1.0, 120.0, -0.1, 0.50, -0.40, 1.30, 1.40, 0.60, 0.36],
            [305.0, 2.0, 150.0, 0.1, 0.45, -0.35, 1.40, 1.50, 0.65, 0.36],
            [310.0, 3.0, 180.0, 0.2, 0.55, -0.30, 1.50, 1.60, 0.70, 0.36],
            [320.0, 4.0, 200.0, 0.3, 0.60, -0.20, 1.60, 1.70, 0.80, 0.36],
            [299.0, 0.8, 90.0, -0.2, 0.30, -0.50, 1.10, 1.20, 0.50, 0.36],
            [302.0, 1.2, 100.0, -0.1, 0.35, -0.45, 1.20, 1.30, 0.55, 0.36],
        ],
        columns=FEATURES,
    )

    y = pd.Series([1, 1, 1, 0, 0, 0])

    return X, y


def test_random_forest_trains_with_both_classes():
    X, y = make_synthetic_training_data()

    result = train_random_forest(X, y)

    assert result.model_version == "rf-v1"
    assert result.feature_columns == FEATURES
    assert result.model.n_estimators == 300


def test_random_forest_requires_both_classes():
    X, _ = make_synthetic_training_data()

    y = pd.Series([1, 1, 1, 1, 1, 1])

    with pytest.raises(
        ValueError,
        match="both positive and negative classes",
    ):
        train_random_forest(X, y)


def test_random_forest_rejects_empty_features():
    X = pd.DataFrame(columns=FEATURES)
    y = pd.Series(dtype=int)

    with pytest.raises(
        ValueError,
        match="feature matrix is empty",
    ):
        train_random_forest(X, y)


def test_random_forest_rejects_length_mismatch():
    X, y = make_synthetic_training_data()

    with pytest.raises(
        ValueError,
        match="same number of rows",
    ):
        train_random_forest(X, y.iloc[:-1])