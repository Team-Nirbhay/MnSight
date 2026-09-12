from pathlib import Path

import pandas as pd

from models.production.forecast import ProductionForecaster
from models.shortfall.shortfall import predict_shortfall
from shared.mnsight_io.schemas.shortfall import (
    ShortfallResult,
    ShortfallStatus,
)


DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx"
)


def test_mt5_mt6_shortfall_integration():
    data = pd.read_excel(
        DATA_PATH,
        sheet_name="Clean_Dataset",
    )

    historical_data = data.iloc[:-7].copy()
    future_data = data.iloc[-7:].copy()

    forecaster = ProductionForecaster(
        model_version="xgb-v1"
    )

    forecast_points = forecaster.forecast(
        historical_data=historical_data,
        future_data=future_data,
        horizon_days=7,
    )

    assert len(forecast_points) == 7

    for point in forecast_points:
        unavailable = predict_shortfall(
            forecast=point.predicted_production,
            mine_id="M01",
            target=None,
        )

        assert unavailable.available is False
        assert unavailable.mine_id == "M01"
        assert unavailable.forecast == point.predicted_production
        assert unavailable.shortfall is None

        test_target = point.predicted_production + 500.0

        result = predict_shortfall(
            forecast=point.predicted_production,
            mine_id="M01",
            target=test_target,
        )

        assert isinstance(result, ShortfallResult)
        assert result.mine_id == "M01"
        assert result.target == test_target
        assert result.forecast == point.predicted_production
        assert result.shortfall == 500.0
        assert result.status == ShortfallStatus.SHORTFALL


if __name__ == "__main__":
    test_mt5_mt6_shortfall_integration()
    print("MT5 -> MT6 integration test passed.")