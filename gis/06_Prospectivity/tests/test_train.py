import sys
from pathlib import Path

import pandas as pd
import pytest

MODULE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(MODULE_DIR))

from train import check_training_gate


def test_training_gate_blocks_zero_labels():
    labels = pd.DataFrame({
        "grid_id": [],
        "label": [],
    })

    with pytest.raises(
        RuntimeError,
        match="both verified positive and negative",
    ):
        check_training_gate(labels)


def test_training_gate_blocks_positive_only():
    labels = pd.DataFrame({
        "grid_id": ["CELL_0001"],
        "label": [1],
    })

    with pytest.raises(
        RuntimeError,
        match="both verified positive and negative",
    ):
        check_training_gate(labels)


def test_training_gate_blocks_negative_only():
    labels = pd.DataFrame({
        "grid_id": ["CELL_0001"],
        "label": [0],
    })

    with pytest.raises(
        RuntimeError,
        match="both verified positive and negative",
    ):
        check_training_gate(labels)


def test_training_gate_accepts_both_classes():
    labels = pd.DataFrame({
        "grid_id": ["CELL_0001", "CELL_0002"],
        "label": [1, 0],
    })

    check_training_gate(labels)