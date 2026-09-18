from pathlib import Path

import pandas as pd


GRID_PATH = (
    Path(__file__).resolve().parents[1]
    / "07_Grid"
    / "balaghat_ml_feature_grid_100m.csv"
)


def load_grid(path: Path = GRID_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Grid not found: {path}")

    grid = pd.read_csv(path)

    required = {
        "grid_id",
        "centroid_lat",
        "centroid_lon",
        "cell_size_m",
    }

    missing = required - set(grid.columns)

    if missing:
        raise ValueError(f"Grid is missing columns: {sorted(missing)}")

    return grid


def find_nearest_cell(
    latitude: float,
    longitude: float,
    grid: pd.DataFrame,
) -> pd.Series:
    distances = (
        (grid["centroid_lat"] - latitude) ** 2
        + (grid["centroid_lon"] - longitude) ** 2
    )

    index = distances.idxmin()

    return grid.loc[index]


if __name__ == "__main__":
    grid = load_grid()

    print("MT4 OCCURRENCE MAPPING")
    print("----------------------")
    print(f"Grid cells: {len(grid)}")
    print("Status: READY")