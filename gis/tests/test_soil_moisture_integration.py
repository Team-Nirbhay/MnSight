"""
Automated Regression Test Suite for ESA CCI Soil Moisture Integration
Artifact: Balaghat 100m ML Feature Grid (CSV & GeoJSON)

Tests all 15 required scientific integrity and schema preservation criteria.
Executable directly via `python gis/tests/test_soil_moisture_integration.py` or via pytest.
"""

import os
import csv
import json
import subprocess
import unittest

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
GRID_CSV_PATH = os.path.join(WORKSPACE_DIR, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.csv")
GRID_GEOJSON_PATH = os.path.join(WORKSPACE_DIR, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.geojson")
METADATA_JSON_PATH = os.path.join(WORKSPACE_DIR, "gis", "03_Preprocessed", "soil_moisture_processing_metadata.json")


def get_git_baseline_file(relative_path: str) -> str:
    """Retrieves file contents from pre-integration Git history (origin/main, de157d1, or HEAD~1)."""
    for ref in ["origin/main", "de157d1", "HEAD~1"]:
        try:
            return subprocess.check_output(
                ["git", "show", f"{ref}:{relative_path}"],
                cwd=WORKSPACE_DIR,
                text=True,
                encoding="utf-8"
            )
        except Exception:
            continue
    raise RuntimeError(f"Could not load Git baseline for {relative_path}")


class TestSoilMoistureIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Load CSV
        with open(GRID_CSV_PATH, "r", encoding="utf-8") as f:
            cls.csv_rows = list(csv.DictReader(f))
            cls.csv_headers = list(cls.csv_rows[0].keys())

        # Load GeoJSON
        with open(GRID_GEOJSON_PATH, "r", encoding="utf-8") as f:
            cls.geojson_data = json.load(f)
            cls.features = cls.geojson_data.get("features", [])

        # Load Git Baselines
        baseline_csv_str = get_git_baseline_file("gis/07_Grid/balaghat_ml_feature_grid_100m.csv")
        cls.baseline_csv_rows = list(csv.DictReader(baseline_csv_str.splitlines()))
        cls.baseline_csv_headers = list(cls.baseline_csv_rows[0].keys())

        baseline_gj_str = get_git_baseline_file("gis/07_Grid/balaghat_ml_feature_grid_100m.geojson")
        cls.baseline_geojson_data = json.loads(baseline_gj_str)
        cls.baseline_features = cls.baseline_geojson_data.get("features", [])

    def test_01_csv_has_exactly_357_data_rows(self):
        """1. CSV has exactly 357 data rows."""
        self.assertEqual(len(self.csv_rows), 357)

    def test_02_geojson_has_exactly_357_features(self):
        """2. GeoJSON has exactly 357 features."""
        self.assertEqual(len(self.features), 357)

    def test_03_csv_has_exactly_357_unique_cell_ids(self):
        """3. CSV has exactly 357 unique CELL IDs."""
        cell_ids = [r["grid_id"] for r in self.csv_rows]
        self.assertEqual(len(cell_ids), 357)
        self.assertEqual(len(set(cell_ids)), 357)

    def test_04_geojson_has_exactly_357_unique_cell_ids(self):
        """4. GeoJSON has exactly 357 unique CELL IDs."""
        cell_ids = [f["properties"].get("grid_id") for f in self.features]
        self.assertEqual(len(cell_ids), 357)
        self.assertEqual(len(set(cell_ids)), 357)

    def test_05_csv_and_geojson_contain_same_cell_ids(self):
        """5. CSV and GeoJSON contain the same CELL IDs in matching order."""
        csv_ids = [r["grid_id"] for r in self.csv_rows]
        gj_ids = [f["properties"].get("grid_id") for f in self.features]
        self.assertEqual(csv_ids, gj_ids)

    def test_06_soil_moisture_m3m3_exists(self):
        """6. soil_moisture_m3m3 exists in both CSV and GeoJSON."""
        self.assertIn("soil_moisture_m3m3", self.csv_headers)
        for f in self.features:
            self.assertIn("soil_moisture_m3m3", f["properties"])

    def test_07_soil_moisture_m3m3_has_357_non_null_values(self):
        """7. soil_moisture_m3m3 has 357 non-null values."""
        csv_vals = [r["soil_moisture_m3m3"] for r in self.csv_rows]
        self.assertTrue(all(v is not None and v != "" for v in csv_vals))
        self.assertEqual(len(csv_vals), 357)

        gj_vals = [f["properties"].get("soil_moisture_m3m3") for f in self.features]
        self.assertTrue(all(v is not None for v in gj_vals))
        self.assertEqual(len(gj_vals), 357)

    def test_08_all_populated_soil_moisture_values_are_numeric(self):
        """8. All populated soil-moisture values are numeric."""
        for r in self.csv_rows:
            val = float(r["soil_moisture_m3m3"])
            self.assertIsInstance(val, float)
            self.assertFalse(val != val)  # Not NaN

        for f in self.features:
            val = f["properties"]["soil_moisture_m3m3"]
            self.assertTrue(isinstance(val, (int, float)))

    def test_09_all_populated_values_equal_selected_processing_mode_value(self):
        """9. All populated values equal the selected processing-mode value (0.3612 m³/m³)."""
        expected_val = 0.3612
        for r in self.csv_rows:
            self.assertAlmostEqual(float(r["soil_moisture_m3m3"]), expected_val, places=4)

        for f in self.features:
            self.assertAlmostEqual(float(f["properties"]["soil_moisture_m3m3"]), expected_val, places=4)

    def test_10_csv_coordinates_are_preserved(self):
        """10. CSV coordinates (lat, lon, easting, northing) are preserved vs baseline."""
        coord_cols = ["centroid_lat", "centroid_lon", "centroid_easting_utm44n", "centroid_northing_utm44n"]
        for base, curr in zip(self.baseline_csv_rows, self.csv_rows):
            for col in coord_cols:
                self.assertEqual(base[col], curr[col], f"Coordinate drift in {col}")

    def test_11_geojson_geometries_are_preserved(self):
        """11. GeoJSON geometries are preserved vs baseline."""
        for base_feat, curr_feat in zip(self.baseline_features, self.features):
            self.assertEqual(base_feat["geometry"], curr_feat["geometry"])

    def test_12_geojson_crs_remains_epsg_4326(self):
        """12. GeoJSON CRS remains EPSG:4326."""
        crs_output = self.geojson_data.get("grid_specification", {}).get("crs_output", "")
        self.assertIn("EPSG:4326", crs_output)
        # Coordinate sanity check: Balaghat is roughly ~80.2°E, ~21.8°N
        first_coord = self.features[0]["geometry"]["coordinates"][0][0]
        self.assertGreater(first_coord[0], 80.0)
        self.assertLess(first_coord[0], 81.0)
        self.assertGreater(first_coord[1], 21.0)
        self.assertLess(first_coord[1], 22.0)

    def test_13_non_target_csv_columns_remain_unchanged(self):
        """13. Non-target CSV columns remain unchanged vs baseline."""
        for i, (base, curr) in enumerate(zip(self.baseline_csv_rows, self.csv_rows)):
            for col in self.baseline_csv_headers:
                if col != "soil_moisture_m3m3":
                    self.assertEqual(
                        base[col], curr[col],
                        f"Row {i} column {col} changed from '{base[col]}' to '{curr[col]}'"
                    )

    def test_14_non_target_geojson_properties_remain_unchanged(self):
        """14. Non-target GeoJSON properties remain unchanged vs baseline."""
        for i, (bf, cf) in enumerate(zip(self.baseline_features, self.features)):
            bp = bf["properties"]
            cp = cf["properties"]
            for k in bp:
                if k != "soil_moisture_m3m3":
                    self.assertEqual(
                        bp[k], cp[k],
                        f"Feature {i} property {k} changed from '{bp[k]}' to '{cp[k]}'"
                    )

    def test_15_no_unexpected_columns_are_introduced(self):
        """15. No unexpected columns are introduced."""
        self.assertEqual(self.csv_headers, self.baseline_csv_headers)
        base_prop_keys = set(self.baseline_features[0]["properties"].keys())
        curr_prop_keys = set(self.features[0]["properties"].keys())
        self.assertEqual(curr_prop_keys, base_prop_keys)


if __name__ == "__main__":
    unittest.main(verbosity=2)
