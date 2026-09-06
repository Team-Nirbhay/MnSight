from typing import Any

class GeoJSONValidationError(ValueError):
    pass

def validate_geojson(data: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise GeoJSONValidationError("GeoJSON must be an object")
    if data.get("type") not in {"Feature", "FeatureCollection"}:
        raise GeoJSONValidationError("GeoJSON type must be Feature or FeatureCollection")
    if data["type"] == "Feature":
        _validate_feature(data)
    else:
        features = data.get("features")
        if not isinstance(features, list):
            raise GeoJSONValidationError("FeatureCollection.features must be a list")
        for feature in features:
            _validate_feature(feature)
    return data

def _validate_feature(feature: dict[str, Any]) -> None:
    if not isinstance(feature, dict) or feature.get("type") != "Feature":
        raise GeoJSONValidationError("Each GeoJSON feature must have type='Feature'")
    geometry = feature.get("geometry")
    if not isinstance(geometry, dict):
        raise GeoJSONValidationError("Feature.geometry must be an object")
    coords = geometry.get("coordinates")
    _validate_coordinates(coords)

def _validate_coordinates(coords: Any) -> None:
    if not isinstance(coords, list) or len(coords) < 2:
        raise GeoJSONValidationError("Coordinates must contain [longitude, latitude]")
    lon, lat = coords[0], coords[1]
    if not isinstance(lon, (int, float)) or not isinstance(lat, (int, float)):
        raise GeoJSONValidationError("Longitude and latitude must be numeric")
    if not -180 <= lon <= 180:
        raise GeoJSONValidationError("GeoJSON longitude must be between -180 and 180")
    if not -90 <= lat <= 90:
        raise GeoJSONValidationError("GeoJSON latitude must be between -90 and 90")
