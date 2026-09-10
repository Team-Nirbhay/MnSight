from models.shortfall.shortfall import predict_shortfall
from shared.mnsight_io.schemas.shortfall import (
    ShortfallResult,
    ShortfallStatus,
)


def test_target_unavailable():
    result = predict_shortfall(
        forecast=4300.0,
        target=None,
    )

    assert result["available"] is False
    assert result["mine_id"] == "M01"
    assert result["target"] is None
    assert result["forecast"] == 4300.0
    assert result["shortfall"] is None


def test_shortfall():
    result = predict_shortfall(
        forecast=4300.0,
        target=5000.0,
    )

    assert isinstance(result, ShortfallResult)
    assert result.mine_id == "M01"
    assert result.target == 5000.0
    assert result.forecast == 4300.0
    assert result.shortfall == 700.0
    assert result.status == ShortfallStatus.SHORTFALL


def test_no_shortfall():
    result = predict_shortfall(
        forecast=5200.0,
        target=5000.0,
    )

    assert isinstance(result, ShortfallResult)
    assert result.shortfall == 0.0
    assert result.status == ShortfallStatus.NO_SHORTFALL


if __name__ == "__main__":
    test_target_unavailable()
    test_shortfall()
    test_no_shortfall()
    print("All MT6 shortfall tests passed.")