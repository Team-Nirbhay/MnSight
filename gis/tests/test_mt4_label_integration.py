"""
Automated Regression Test Suite for MT4 Ground Truth Label Integration & Non-Destructive Preservation
Artifacts under test:
  - gis/06_Labels/balaghat_mt4_verified_positive_points.csv
  - gis/06_Labels/balaghat_mt4_verified_positive_points.geojson
  - gis/06_Labels/MT4_LABEL_READINESS.md
  - gis/07_Grid/balaghat_ml_feature_grid_100m.csv
  - gis/07_Grid/balaghat_ml_feature_grid_100m.geojson

Validates all 10 criteria specified in Phase 2E of the MT4 Label Integration task.
"""

import os
import csv
import json
import subprocess
import unittest

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GRID_CSV_PATH = os.path.join(WORKSPACE_DIR, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.csv")
GRID_GEOJSON_PATH = os.path.join(WORKSPACE_DIR, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.geojson")
LABEL_CSV_PATH = os.path.join(WORKSPACE_DIR, "gis", "06_Labels", "balaghat_mt4_verified_positive_points.csv")
LABEL_GEOJSON_PATH = os.path.join(WORKSPACE_DIR, "gis", "06_Labels", "balaghat_mt4_verified_positive_points.geojson")
LABEL_READINESS_PATH = os.path.join(WORKSPACE_DIR, "gis", "06_Labels", "MT4_LABEL_READINESS.md")
BOUNDARY_CSV_PATH = os.path.join(WORKSPACE_DIR, "gis", "01_AOI", "boundary_source.csv")


def get_git_baseline_file(relative_path: str) -> str:
    """Retrieves file contents from pre-existing Git history to verify zero drift."""
    for ref in ["HEAD", "origin/feature/utkarsh-gis", "origin/main", "HEAD~1"]:
        try:
            return subprocess.check_output(
                ["git", "show", f"{ref}:{relative_path}"],
                cwd=WORKSPACE_DIR,
                text=True,
                encoding="utf-8",
                stderr=subprocess.DEVNULL,
            )
        except Exception:
            continue
    raise RuntimeError(f"Could not load Git baseline for {relative_path}")


class TestMT4LabelIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # 1. Load current feature grid
        with open(GRID_CSV_PATH, "r", encoding="utf-8") as f:
            cls.grid_rows = list(csv.DictReader(f))
            cls.grid_headers = list(cls.grid_rows[0].keys())

        with open(GRID_GEOJSON_PATH, "r", encoding="utf-8") as f:
            cls.grid_geojson = json.load(f)
            cls.grid_features = cls.grid_geojson.get("features", [])

        # 2. Load Git baseline of grid
        baseline_csv_str = get_git_baseline_file("gis/07_Grid/balaghat_ml_feature_grid_100m.csv")
        cls.baseline_grid_rows = list(csv.DictReader(baseline_csv_str.splitlines()))

        # 3. Load label artifacts
        with open(LABEL_CSV_PATH, "r", encoding="utf-8") as f:
            cls.label_rows = list(csv.DictReader(f))
            cls.label_headers = list(cls.label_rows[0].keys())

        with open(LABEL_GEOJSON_PATH, "r", encoding="utf-8") as f:
            cls.label_geojson = json.load(f)
            cls.label_features = cls.label_geojson.get("features", [])

    def test_01_existing_gis_grid_still_contains_exactly_357_cells(self):
        """Criterion 1: Existing GIS grid still contains exactly 357 cells."""
        self.assertEqual(len(self.grid_rows), 357)
        self.assertEqual(len(self.grid_features), 357)

    def test_02_existing_cell_ids_remain_unchanged(self):
        """Criterion 2: Existing cell IDs remain unchanged."""
        current_ids = [r["grid_id"] for r in self.grid_rows]
        baseline_ids = [r["grid_id"] for r in self.baseline_grid_rows]
        self.assertEqual(current_ids, baseline_ids)
        self.assertEqual(len(set(current_ids)), 357)
        self.assertEqual(current_ids[0], "CELL_0001")
        self.assertEqual(current_ids[-1], "CELL_0357")

    def test_03_existing_gis_feature_values_remain_unchanged(self):
        """Criterion 3: Existing GIS feature values remain unchanged."""
        for i, (base_r, curr_r) in enumerate(zip(self.baseline_grid_rows, self.grid_rows)):
            self.assertEqual(base_r, curr_r, f"Row {i} ({curr_r['grid_id']}) drifted from Git baseline")
        # Ensure no label column was injected into the feature grid
        self.assertNotIn("label", self.grid_headers)
        self.assertNotIn("label_status", self.grid_headers)

    def test_04_exactly_two_verified_positive_records_exist_in_label_artifact(self):
        """Criterion 4: Exactly 2 verified positive records exist in the new label artifact."""
        self.assertEqual(len(self.label_rows), 2)
        self.assertEqual(len(self.label_features), 2)
        record_ids_csv = [r["record_id"] for r in self.label_rows]
        record_ids_gj = [f["properties"]["record_id"] for f in self.label_features]
        self.assertEqual(record_ids_csv, ["BAL_MN_001", "BAL_MN_002"])
        self.assertEqual(record_ids_gj, ["BAL_MN_001", "BAL_MN_002"])
        for r in self.label_rows:
            self.assertEqual(r["label"], "1")
            self.assertEqual(r["label_status"], "POSITIVE_VERIFIED")
        for f in self.label_features:
            self.assertEqual(f["properties"]["label"], 1)
            self.assertEqual(f["properties"]["label_status"], "POSITIVE_VERIFIED")

    def test_05_both_positive_coordinates_are_unchanged(self):
        """Criterion 5: Both positive coordinates match Pratik's exact supplied values."""
        expected_coords = {
            "BAL_MN_001": (21.84995, 80.22672),
            "BAL_MN_002": (21.85000, 80.23333),
        }
        for r in self.label_rows:
            rid = r["record_id"]
            expected_lat, expected_lon = expected_coords[rid]
            self.assertAlmostEqual(float(r["latitude"]), expected_lat, places=5)
            self.assertAlmostEqual(float(r["longitude"]), expected_lon, places=5)

    def test_06_both_positive_points_are_marked_outside_current_grid(self):
        """Criterion 6: Both positive points are marked outside the current grid and AOI."""
        for r in self.label_rows:
            self.assertEqual(r["in_current_aoi"], "false")
            self.assertEqual(r["in_current_grid"], "false")
            self.assertEqual(r["grid_cell_id"], "null")
        for f in self.label_features:
            props = f["properties"]
            self.assertFalse(props["in_current_aoi"])
            self.assertFalse(props["in_current_grid"])
            self.assertIsNone(props["grid_cell_id"])

    def test_07_no_negative_labels_were_generated(self):
        """Criterion 7: No negative labels (label=0) were generated anywhere."""
        for r in self.label_rows:
            self.assertNotEqual(r["label"], "0")
        for f in self.label_features:
            self.assertNotEqual(f["properties"]["label"], 0)
        # Check readiness document explicitly warns against negative synthesis
        with open(LABEL_READINESS_PATH, "r", encoding="utf-8") as f:
            readiness_text = f.read()
        self.assertIn("MUST NOT", readiness_text)
        self.assertIn("converted automatically into `label = 0`", readiness_text)
        self.assertIn("MODEL TRAINING NOT YET DEFENSIBLE", readiness_text)

    def test_08_boundary_pillars_are_not_labels(self):
        """Criterion 8: 17 AOI boundary pillars are not treated as labels."""
        if os.path.exists(BOUNDARY_CSV_PATH):
            with open(BOUNDARY_CSV_PATH, "r", encoding="utf-8") as f:
                boundary_rows = list(csv.DictReader(f))
            boundary_headers = list(boundary_rows[0].keys())
            self.assertNotIn("label", boundary_headers)
            self.assertNotIn("label_status", boundary_headers)
        # Label file only has BAL_MN_001 and BAL_MN_002
        label_ids = set(r["record_id"] for r in self.label_rows)
        self.assertEqual(label_ids, {"BAL_MN_001", "BAL_MN_002"})

    def test_09_csv_and_geojson_coordinate_consistency_is_valid(self):
        """Criterion 9: CSV and GeoJSON coordinate and property consistency is valid."""
        csv_by_id = {r["record_id"]: r for r in self.label_rows}
        gj_by_id = {f["properties"]["record_id"]: f for f in self.label_features}

        for rid in ["BAL_MN_001", "BAL_MN_002"]:
            csv_rec = csv_by_id[rid]
            gj_feat = gj_by_id[rid]

            csv_lat = float(csv_rec["latitude"])
            csv_lon = float(csv_rec["longitude"])
            gj_lon, gj_lat = gj_feat["geometry"]["coordinates"]

            self.assertAlmostEqual(csv_lat, gj_lat, places=5)
            self.assertAlmostEqual(csv_lon, gj_lon, places=5)
            self.assertEqual(int(csv_rec["label"]), gj_feat["properties"]["label"])
            self.assertEqual(csv_rec["label_status"], gj_feat["properties"]["label_status"])

    def test_10_geojson_coordinate_order_is_longitude_latitude(self):
        """Criterion 10: GeoJSON coordinate order is strictly [longitude, latitude]."""
        for f in self.label_features:
            coords = f["geometry"]["coordinates"]
            self.assertEqual(len(coords), 2)
            lon, lat = coords
            # Balaghat lon is ~80.2°E, lat is ~21.8°N
            self.assertGreater(lon, 80.0, f"Expected longitude > 80.0, got {lon}")
            self.assertLess(lon, 81.0, f"Expected longitude < 81.0, got {lon}")
            self.assertGreater(lat, 21.0, f"Expected latitude > 21.0, got {lat}")
            self.assertLess(lat, 22.0, f"Expected latitude < 22.0, got {lat}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
