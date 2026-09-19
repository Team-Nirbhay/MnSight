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

def test_forecast_with_independent_future_inputs(dataset):
    historical_data=dataset.iloc[-60:].copy()
    start_date=pd.to_datetime(historical_data["record_date"].iloc[-1])+pd.Timedelta(days=1)
    future_data=pd.DataFrame({
        "record_date":pd.date_range(start=start_date,periods=7,freq="D"),
        "downtime_hours":[2.0,3.0,1.5,2.5,4.0,2.0,3.5],
        "blasting_delay_hours":[1.0,1.5,0.5,1.0,2.0,1.0,1.5],
        "working_hours":[8.0,8.0,8.5,8.0,7.5,8.0,8.0],
        "rainfall_mm":[0.0,5.0,2.0,0.0,10.0,3.0,0.0],
        "temperature_celsius":[28.0,27.0,29.0,30.0,26.0,28.0,29.0],
        "soil_moisture_percent":[45.0,48.0,47.0,44.0,52.0,49.0,46.0],
    })
    forecaster=ProductionForecaster(model_version="xgb-v1")
    forecast_points=forecaster.forecast(
        historical_data=historical_data,
        future_data=future_data,
        horizon_days=7,
    )
    assert len(forecast_points)==7
    assert [point.date for point in forecast_points]==future_data["record_date"].dt.date.tolist()
    assert all(point.predicted_production>=0 for point in forecast_points)
def test_forecast_rejects_non_future_dates(dataset):
    historical_data=dataset.iloc[-60:].copy()
    last_historical_date=pd.to_datetime(historical_data["record_date"].max())
    future_data=pd.DataFrame({
        "record_date":pd.date_range(start=last_historical_date,periods=7,freq="D"),
        "downtime_hours":[2.0]*7,
        "blasting_delay_hours":[1.0]*7,
        "working_hours":[8.0]*7,
        "rainfall_mm":[0.0]*7,
        "temperature_celsius":[28.0]*7,
        "soil_moisture_percent":[45.0]*7,
    })
    forecaster=ProductionForecaster(model_version="xgb-v1")
    with pytest.raises(ValueError,match="(?i)future"):
        forecaster.forecast(
            historical_data=historical_data,
            future_data=future_data,
            horizon_days=7,
        )
