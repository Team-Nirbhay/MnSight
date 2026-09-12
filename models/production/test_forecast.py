from pathlib import Path

import pandas as pd
import pytest

from models.production.forecast import ProductionForecaster
from shared.mnsight_io.schemas.forecast import ProductionForecastResult


DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx"
)


@pytest.fixture
def dataset():
    return pd.read_excel(
        DATA_PATH,
        sheet_name="Clean_Dataset",
    )


@pytest.mark.parametrize("horizon", [7, 30, 90])
def test_forecast_horizon(dataset, horizon):
    historical_data = dataset.iloc[:-horizon].copy()
    future_data = dataset.iloc[-horizon:].copy()

    forecaster = ProductionForecaster(
        model_version="xgb-v1"
    )

    forecast_points = forecaster.forecast(
        historical_data=historical_data,
        future_data=future_data,
        horizon_days=horizon,
    )

    assert len(forecast_points) == horizon

    expected_dates = (
        pd.to_datetime(future_data["record_date"])
        .dt.date
        .tolist()
    )

    actual_dates = [
        point.date
        for point in forecast_points
    ]

    assert actual_dates == expected_dates

    assert all(
        point.predicted_production >= 0
        for point in forecast_points
    )


@pytest.mark.parametrize("horizon", [7, 30, 90])
def test_production_forecast_result(dataset, horizon):
    historical_data = dataset.iloc[:-horizon].copy()
    future_data = dataset.iloc[-horizon:].copy()

    historical_data["mine_id"] = "M01"

    forecaster = ProductionForecaster(
        model_version="xgb-v1"
    )

    result = forecaster.predict(
        mine_id="M01",
        historical_data=historical_data,
        future_data=future_data,
        horizon_days=horizon,
    )

    assert isinstance(
        result,
        ProductionForecastResult,
    )

    assert result.schema_version == "1.0"
    assert result.mine_id == "M01"
    assert result.horizon_days == horizon
    assert result.model_version == "xgb-v1"

    assert len(result.forecast) == horizon

    assert all(
        point.predicted_production >= 0
        for point in result.forecast
    )