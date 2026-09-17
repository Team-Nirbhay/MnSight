from pydantic import BaseModel, ConfigDict

from shared.mnsight_io.shortfall import calculate_shortfall
from shared.mnsight_io.schemas.shortfall import ShortfallResult


CANONICAL_MINE_ID = "M01"
SCHEMA_VERSION = "1.0"
PRODUCTION_UNIT = "tonnes"


class ShortfallUnavailableResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: str
    available: bool
    mine_id: str
    target: None
    forecast: float
    shortfall: None
    status: None
    risk_level: None
    shortfall_probability: None
    drivers: None
    unit: str
    reason: str


def predict_shortfall(
    forecast: float,
    target: float | None = None,
    mine_id: str = CANONICAL_MINE_ID,
) -> ShortfallResult | ShortfallUnavailableResult:
    """
    Calculate production shortfall when an authoritative target is available.

    If target is unavailable, return an explicit typed unavailable result
    instead of inventing or hardcoding a target value.
    """

    if forecast < 0:
        raise ValueError(
            "forecast must be greater than or equal to 0."
        )

    if target is not None and target < 0:
        raise ValueError(
            "target must be greater than or equal to 0."
        )

    if not mine_id:
        raise ValueError(
            "mine_id must not be empty."
        )

    if target is None:
        return ShortfallUnavailableResult(
            schema_version=SCHEMA_VERSION,
            available=False,
            mine_id=mine_id,
            target=None,
            forecast=float(forecast),
            shortfall=None,
            status=None,
            risk_level=None,
            shortfall_probability=None,
            drivers=None,
            unit=PRODUCTION_UNIT,
            reason="Production target is not currently available.",
        )

    return calculate_shortfall(
        mine_id=mine_id,
        target=float(target),
        forecast=float(forecast),
    )