import sys
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = MODULE_DIR.parents[1]
sys.path.insert(0, str(MODULE_DIR))
sys.path.insert(0, str(PROJECT_ROOT))

import run_pipeline


def test_pipeline_blocks_without_ground_truth(tmp_path, monkeypatch):
    output_path = tmp_path / "prospectivity_predictions.csv"

    monkeypatch.setattr(
        run_pipeline,
        "OUTPUT_PATH",
        output_path,
    )

    result = run_pipeline.run_pipeline()

    assert result is False
    assert not output_path.exists()