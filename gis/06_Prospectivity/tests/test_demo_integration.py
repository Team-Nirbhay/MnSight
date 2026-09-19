"""
Unit and Integration Tests for MT4 Synthetic Demo Mode.
Validates:
1. Synthetic fixture loads.
2. All synthetic records contain SYNTHETIC_DEMO.
3. Both labels 0 and 1 exist in synthetic fixture.
4. DEMO training succeeds.
5. Model can be saved and loaded (serialization).
6. 357 predictions are produced from the grid.
7. Prospectivity scores are within [0.0, 100.0].
8. Classes are LOW, MEDIUM, or HIGH.
9. Every prediction validates against shared ProspectivityResult contract.
10. REAL training remains strictly BLOCKED.
11. Synthetic mode cannot modify real label files or grid files.
"""

from pathlib import Path
import sys
import pytest
import pandas as pd

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_DIR.parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from data_loader import load_feature_grid, get_feature_matrix
from model import train_random_forest, save_model, load_model, ProspectivityModel
from predict import predict_prospectivity
from train import (
    check_training_gate,
    load_demo_labels,
    load_verified_labels,
    load_labels,
    prepare_training_labels,
    LABEL_PATH,
    DEMO_LABEL_PATH,
)
from run_pipeline import build_training_data, run_pipeline
from shared.mnsight_io.schemas.prospectivity import (
    ProspectivityResult,
    ProspectivityClass,
)


def test_01_synthetic_fixture_loads():
    """1. Synthetic fixture loads successfully and has 357 rows."""
    assert DEMO_LABEL_PATH.exists()
    labels = load_demo_labels()
    assert len(labels) == 357
    assert "record_id" in labels.columns
    assert "label" in labels.columns
    assert "label_status" in labels.columns
    assert "grid_cell_id" in labels.columns
    assert "in_current_grid" in labels.columns


def test_02_all_synthetic_records_contain_synthetic_demo():
    """2. Every record in the synthetic demo file has label_status='SYNTHETIC_DEMO'."""
    labels = load_demo_labels()
    assert (labels["label_status"] == "SYNTHETIC_DEMO").all()
    for _, row in labels.iterrows():
        assert row["label_status"] == "SYNTHETIC_DEMO"
        assert row["record_id"].startswith("SYN_DEMO_")


def test_03_both_labels_0_and_1_exist():
    """3. Both positive (1) and negative (0) labels exist in the synthetic dataset."""
    labels = load_demo_labels()
    pos_count = (labels["label"] == 1).sum()
    neg_count = (labels["label"] == 0).sum()
    assert pos_count > 0, "Expected at least 1 positive synthetic label"
    assert neg_count > 0, "Expected at least 1 negative synthetic label"
    assert pos_count + neg_count == len(labels)


def test_04_demo_training_succeeds():
    """4. In DEMO mode, training gate permits training and Random Forest fits successfully."""
    grid = load_feature_grid()
    demo_labels = load_demo_labels()
    training_labels = prepare_training_labels(grid, demo_labels)

    # Gate must not raise
    check_training_gate(training_labels, mode="demo")

    X, y = build_training_data(grid, training_labels)
    model = train_random_forest(X, y, model_version="mt4-demo-rf-v1")
    assert isinstance(model, ProspectivityModel)
    assert model.model_version == "mt4-demo-rf-v1"
    assert len(model.feature_columns) == 10


def test_05_model_can_be_saved_and_loaded(tmp_path):
    """5. Model artifact can be saved and deserialized without corruption."""
    grid = load_feature_grid()
    demo_labels = load_demo_labels()
    training_labels = prepare_training_labels(grid, demo_labels)
    X, y = build_training_data(grid, training_labels)
    original_model = train_random_forest(X, y, model_version="mt4-demo-test-v1")

    saved_path = tmp_path / "test_model.joblib"
    save_model(original_model, saved_path)
    assert saved_path.exists()

    loaded = load_model(saved_path)
    assert loaded.model_version == "mt4-demo-test-v1"
    assert loaded.feature_columns == original_model.feature_columns


def test_06_to_09_predictions_validity_and_schema():
    """6–9. Generates 357 predictions, scores 0-100, valid classes, conforms to ProspectivityResult."""
    grid = load_feature_grid()
    demo_labels = load_demo_labels()
    training_labels = prepare_training_labels(grid, demo_labels)
    X, y = build_training_data(grid, training_labels)
    model = train_random_forest(X, y, model_version="mt4-demo-rf-v1")

    features = get_feature_matrix(grid)
    predictions = predict_prospectivity(
        model=model,
        features=features,
        grid_ids=grid["grid_id"],
        latitudes=grid["centroid_lat"],
        longitudes=grid["centroid_lon"],
    )

    # 6. Exactly 357 predictions
    assert len(predictions) == 357
    assert len(predictions) == len(grid)

    for p in predictions:
        # 7. Scores within 0–100
        assert 0.0 <= p.prospectivity_score <= 100.0

        # 8. Classes are LOW, MEDIUM, or HIGH
        assert p.prospectivity_class in {
            ProspectivityClass.LOW,
            ProspectivityClass.MEDIUM,
            ProspectivityClass.HIGH,
        }

        # 9. Conforms to ProspectivityResult
        assert isinstance(p, ProspectivityResult)
        assert p.record_id.startswith("CELL_")
        assert -90.0 <= p.latitude <= 90.0
        assert -180.0 <= p.longitude <= 180.0
        assert p.schema_version == "1.0"
        assert p.model_version == "mt4-demo-rf-v1"


def test_10_real_training_remains_blocked():
    """10. In REAL mode, check_training_gate and run_pipeline remain strictly BLOCKED."""
    grid = load_feature_grid()
    real_labels = load_verified_labels()
    real_training_labels = prepare_training_labels(grid, real_labels)

    with pytest.raises(RuntimeError, match="MT4 training blocked"):
        check_training_gate(real_training_labels, mode="real")

    # run_pipeline in real mode must return False
    res = run_pipeline(mode="real")
    assert res is False


def test_11_synthetic_mode_cannot_modify_real_labels():
    """11. Verified real labels file is not modified by synthetic demo operations."""
    real_labels_before = LABEL_PATH.read_text(encoding="utf-8")

    # Run full demo pipeline
    run_pipeline(mode="demo")

    real_labels_after = LABEL_PATH.read_text(encoding="utf-8")
    assert real_labels_before == real_labels_after
    assert "SYNTHETIC_DEMO" not in real_labels_after
