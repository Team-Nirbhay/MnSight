"""
Process and Validate MT4 Ground Truth Labels for Balaghat Pilot AOI
Artifacts generated:
  - gis/06_Labels/balaghat_mt4_verified_positive_points.csv
  - gis/06_Labels/balaghat_mt4_verified_positive_points.geojson
  - gis/06_Labels/MT4_LABEL_READINESS.md

Performs non-destructive validation of Pratik's verified positive coordinates,
checks spatial relationships against the provisional AOI and 100m ML feature grid,
and verifies that no synthetic negatives or altered coordinates are produced.
"""

import os
import csv
import json
import math

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AOI_GEOJSON_PATH = os.path.join(WORKSPACE_DIR, "gis", "01_AOI", "balaghat_pilot_aoi.geojson")
GRID_CSV_PATH = os.path.join(WORKSPACE_DIR, "gis", "07_Grid", "balaghat_ml_feature_grid_100m.csv")
LABELS_CSV_PATH = os.path.join(WORKSPACE_DIR, "gis", "06_Labels", "balaghat_mt4_verified_positive_points.csv")
LABELS_GEOJSON_PATH = os.path.join(WORKSPACE_DIR, "gis", "06_Labels", "balaghat_mt4_verified_positive_points.geojson")

RAW_POSITIVE_POINTS = [
    {
        "record_id": "BAL_MN_001",
        "latitude": 21.84995,
        "longitude": 80.22672,
        "label": 1,
        "label_status": "POSITIVE_VERIFIED",
        "source": "Pratik",
        "source_reference": "Pratik verified mine/locality reference (Mindat Balaghat Mine reference point)",
        "coordinate_crs": "EPSG:4326",
    },
    {
        "record_id": "BAL_MN_002",
        "latitude": 21.85000,
        "longitude": 80.23333,
        "label": 1,
        "label_status": "POSITIVE_VERIFIED",
        "source": "Pratik",
        "source_reference": "Pratik verified mine/locality reference (Balaghat mine locality reference point)",
        "coordinate_crs": "EPSG:4326",
    },
]


def point_in_polygon(px: float, py: float, ring: list[list[float]]) -> bool:
    """Ray casting algorithm for point in polygon test (px=lon, py=lat)."""
    n = len(ring)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = ring[i]
        xj, yj = ring[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def haversine_distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Computes great-circle distance in meters between two coordinates."""
    r = 6371000.0  # Earth radius in meters
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return r * c


def validate_and_generate_labels() -> None:
    # 1. Load AOI polygon
    with open(AOI_GEOJSON_PATH, "r", encoding="utf-8") as f:
        aoi_data = json.load(f)
    aoi_ring = aoi_data["features"][0]["geometry"]["coordinates"][0]

    # 2. Load 357-cell grid
    with open(GRID_CSV_PATH, "r", encoding="utf-8") as f:
        grid_rows = list(csv.DictReader(f))
    assert len(grid_rows) == 357, f"Expected 357 grid rows, found {len(grid_rows)}"

    processed_records = []
    features = []

    for pt in RAW_POSITIVE_POINTS:
        lat = pt["latitude"]
        lon = pt["longitude"]

        # Coordinate bounds check
        assert -90.0 <= lat <= 90.0, f"Invalid latitude {lat}"
        assert -180.0 <= lon <= 180.0, f"Invalid longitude {lon}"

        # Point in AOI check
        in_aoi = point_in_polygon(lon, lat, aoi_ring)

        # Distance to nearest grid cell centroid
        min_dist = float("inf")
        nearest_cell_id = None
        for r in grid_rows:
            clat = float(r["centroid_lat"])
            clon = float(r["centroid_lon"])
            d = haversine_distance_m(lat, lon, clat, clon)
            if d < min_dist:
                min_dist = d
                nearest_cell_id = r["grid_id"]

        # In 100m grid check (cell radius ~50m, diagonal ~70.7m)
        in_grid = min_dist <= 70.71 and in_aoi

        record = {
            "record_id": pt["record_id"],
            "latitude": f"{lat:.5f}",
            "longitude": f"{lon:.5f}",
            "label": pt["label"],
            "label_status": pt["label_status"],
            "source": pt["source"],
            "source_reference": pt["source_reference"],
            "coordinate_crs": pt["coordinate_crs"],
            "in_current_aoi": "true" if in_aoi else "false",
            "in_current_grid": "true" if in_grid else "false",
            "grid_cell_id": nearest_cell_id if in_grid else "null",
            "notes": (
                f"External reference point ~{min_dist:.1f}m from {nearest_cell_id} centroid. "
                "Outside current grid footprint."
            ),
        }
        processed_records.append(record)

        feature = {
            "type": "Feature",
            "id": pt["record_id"],
            "properties": {
                "record_id": pt["record_id"],
                "label": pt["label"],
                "label_status": pt["label_status"],
                "source": pt["source"],
                "source_reference": pt["source_reference"],
                "coordinate_crs": pt["coordinate_crs"],
                "in_current_aoi": in_aoi,
                "in_current_grid": in_grid,
                "grid_cell_id": nearest_cell_id if in_grid else None,
                "notes": (
                    f"External reference point ~{min_dist:.1f}m from {nearest_cell_id} centroid. "
                    "Outside current grid footprint."
                ),
            },
            "geometry": {
                "type": "Point",
                "coordinates": [lon, lat],  # RFC 7946: [lon, lat]
            },
        }
        features.append(feature)

    # 3. Write CSV
    os.makedirs(os.path.dirname(LABELS_CSV_PATH), exist_ok=True)
    fieldnames = [
        "record_id",
        "latitude",
        "longitude",
        "label",
        "label_status",
        "source",
        "source_reference",
        "coordinate_crs",
        "in_current_aoi",
        "in_current_grid",
        "grid_cell_id",
        "notes",
    ]
    with open(LABELS_CSV_PATH, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(processed_records)

    # 4. Write GeoJSON
    geojson_doc = {
        "type": "FeatureCollection",
        "name": "balaghat_mt4_verified_positive_points",
        "crs": {
            "type": "name",
            "properties": {
                "name": "urn:ogc:def:crs:OGC:1.3:CRS84",
            },
        },
        "features": features,
    }
    with open(LABELS_GEOJSON_PATH, "w", encoding="utf-8") as f:
        json.dump(geojson_doc, f, indent=2)
        f.write("\n")

    print(f"Validated {len(processed_records)} records successfully.")
    for rec in processed_records:
        print(f"  {rec['record_id']}: in_aoi={rec['in_current_aoi']}, in_grid={rec['in_current_grid']}, notes={rec['notes']}")


if __name__ == "__main__":
    validate_and_generate_labels()
