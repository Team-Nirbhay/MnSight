from .schemas.shortfall import ShortfallResult, ShortfallStatus, RiskLevel

def calculate_shortfall(
    mine_id: str,
    target: float,
    forecast: float,
    risk_level: RiskLevel | None = None,
    shortfall_probability: float | None = None,
) -> ShortfallResult:
    shortfall = max(target - forecast, 0.0)
    status = ShortfallStatus.SHORTFALL if shortfall > 0 else ShortfallStatus.NO_SHORTFALL
    return ShortfallResult(
        mine_id=mine_id,
        target=target,
        forecast=forecast,
        shortfall=shortfall,
        status=status,
        risk_level=risk_level,
        shortfall_probability=shortfall_probability,
    )
