"""
Script to generate isolated synthetic labels for MT4 Prospectivity development and demo integration.

IMPORTANT:
- This script does NOT modify any real geological data, real labels, or the feature grid.
- Every record generated is explicitly marked with label_status = 'SYNTHETIC_DEMO'.
- The deterministic labeling rule is purely mathematical and serves ONLY to exercise
  the software pipeline end-to-end. It is NOT geological ground truth.
"""

from pathlib import Path
import json
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[3]
GRID_PATH = ROOT_DIR / "gis" / "07_Grid" / "balaghat_ml_feature_grid_100m.csv"
OUTPUT_DIR = Path(__file__).resolve().parent
OUTPUT_CSV = OUTPUT_DIR / "balaghat_mt4_synthetic_demo_labels.csv"
OUTPUT_GEOJSON = OUTPUT_DIR / "balaghat_mt4_synthetic_demo_labels.geojson"


def generate_synthetic_labels():
    if not GRID_PATH.exists():
        raise FileNotFoundError(f"Feature grid not found at {GRID_PATH}")

    grid = pd.read_csv(GRID_PATH)

    # Deterministic heuristic proxy rule for synthetic training exercises:
    # High iron oxide ratio (> 1.45), elevated ridge (> 305m), and sloping terrain (> 1.5 deg).
    is_positive = (
        (grid["iron_oxide_ratio_b04_b02"] > 1.45)
        & (grid["elevation_m"] > 305.0)
        & (grid["slope_deg"] > 1.5)
    )

    rows = []
    features = []

    for idx, row in grid.iterrows():
        cell_id = row["grid_id"]
        lat = float(row["centroid_lat"])
        lon = float(row["centroid_lon"])
        label_val = 1 if is_positive.iloc[idx] else 0
        record_id = f"SYN_DEMO_{idx+1:04d}"

        row_dict = {
            "record_id": record_id,
            "latitude": lat,
            "longitude": lon,
            "label": label_val,
            "label_status": "SYNTHETIC_DEMO",
            "in_current_grid": "true",
            "grid_cell_id": cell_id,
            "source": "SYNTHETIC_DEVELOPMENT_HEURISTIC",
            "notes": (
                "Synthetic development label based on deterministic iron_oxide_ratio > 1.45, "
                "elevation > 305.0m, and slope > 1.5 deg. NOT GEOLOGICAL GROUND TRUTH."
            ),
        }
        rows.append(row_dict)

        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [lon, lat],
            },
            "properties": {
                "record_id": record_id,
                "label": label_val,
                "label_status": "SYNTHETIC_DEMO",
                "in_current_grid": True,
                "grid_cell_id": cell_id,
                "source": "SYNTHETIC_DEVELOPMENT_HEURISTIC",
            },
        }
        features.append(feature)

    out_df = pd.DataFrame(rows)
    out_df.to_csv(OUTPUT_CSV, index=False)
    print(f"Saved {len(out_df)} synthetic records to {OUTPUT_CSV}")
    print(f"Synthetic positives: {(out_df['label'] == 1).sum()}")
    print(f"Synthetic negatives: {(out_df['label'] == 0).sum()}")

    geojson_data = {
        "type": "FeatureCollection",
        "metadata": {
            "purpose": "MT4 Software Pipeline Development and Demonstration Only",
            "warning": "NOT VALIDATED GEOLOGICAL GROUND TRUTH",
            "total_records": len(features),
        },
        "features": features,
    }
    with open(OUTPUT_GEOJSON, "w", encoding="utf-8") as f:
        json.dump(geojson_data, f, indent=2)
    print(f"Saved synthetic GeoJSON to {OUTPUT_GEOJSON}")


if __name__ == "__main__":
    generate_synthetic_labels()
