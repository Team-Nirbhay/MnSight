from pathlib import Path
from typing import Any
import json
import pandas as pd
from .geojson import validate_geojson

def load_csv(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path)

def load_json(path: str | Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def load_geojson(path: str | Path) -> dict[str, Any]:
    return validate_geojson(load_json(path))

def validate_dataframe(df: pd.DataFrame, required_columns: list[str]) -> None:
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

def save_json(data: Any, path: str | Path) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)

def save_geojson(data: dict[str, Any], path: str | Path) -> None:
    save_json(validate_geojson(data), path)
