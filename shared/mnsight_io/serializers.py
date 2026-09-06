from pathlib import Path
from typing import Any
import json
from .geojson import validate_geojson

def to_dict(value: Any) -> dict[str, Any]:
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if not isinstance(value, dict):
        raise TypeError("Expected a Pydantic model or dict")
    return value

def to_json(value: Any) -> str:
    return json.dumps(to_dict(value), indent=2, default=str)

def to_geojson(value: dict[str, Any]) -> dict[str, Any]:
    return validate_geojson(value)

def save_prediction(value: Any, path: str | Path) -> None:
    Path(path).write_text(to_json(value), encoding="utf-8")

def load_prediction(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))
