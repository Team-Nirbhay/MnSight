from pathlib import Path

import pandas as pd


GRID_PATH = (
    Path(__file__).resolve().parents[1]
    / "07_Grid"
    / "balaghat_ml_feature_grid_100m.csv"
)

FEATURE_COLUMNS = [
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

REQUIRED_COLUMNS = [
    "grid_id",
    "centroid_lat",
    "centroid_lon",
    *FEATURE_COLUMNS,
]


def load_feature_grid(path: Path = GRID_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Feature grid not found: {path}")

    df = pd.read_csv(path)

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Feature grid is missing required columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("Feature grid is empty.")

    if df["grid_id"].isna().any():
        raise ValueError("Feature grid contains missing grid_id values.")

    if df["grid_id"].duplicated().any():
        raise ValueError("Feature grid contains duplicate grid_id values.")

    if df[FEATURE_COLUMNS].isna().any().any():
        missing_features = df[FEATURE_COLUMNS].columns[
            df[FEATURE_COLUMNS].isna().any()
        ].tolist()
        raise ValueError(
            f"Model feature columns contain missing values: {missing_features}"
        )

    if not df["centroid_lat"].between(-90, 90).all():
        raise ValueError("Invalid latitude values found.")

    if not df["centroid_lon"].between(-180, 180).all():
        raise ValueError("Invalid longitude values found.")

    return df


def get_feature_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return df[FEATURE_COLUMNS].copy()
if __name__ == "__main__":
    df = load_feature_grid()

    print("MT4 GRID VALIDATION")
    print("-------------------")
    print(f"Rows: {len(df)}")
    print(f"Unique IDs: {df['grid_id'].nunique()}")
    print(f"Features: {len(FEATURE_COLUMNS)}")
    print("Status: PASS")