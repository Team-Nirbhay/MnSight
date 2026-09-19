from datetime import timedelta
import pandas as pd

from shared.mnsight_io.schemas.forecast import (
    ForecastPoint,
    ProductionForecastResult,
)

from models.production.xgboost_predictor import (
    XGBoostProductionPredictor,
)


class ProductionForecaster:
    def __init__(self, model_version="xgb-v1"):
        self.model_version = model_version
        self.predictor = XGBoostProductionPredictor()

    def _create_historical_features(self, df):
        data = df.copy()

        data["record_date"] = pd.to_datetime(data["record_date"])
        data = data.sort_values("record_date").reset_index(drop=True)

        if "actual_production" not in data.columns:
            raise ValueError(
                "Input data must contain actual_production."
            )

        data["lag_1"] = data["actual_production"].shift(1)
        data["lag_7"] = data["actual_production"].shift(7)

        data["rolling_7"] = (
            data["actual_production"]
            .shift(1)
            .rolling(7)
            .mean()
        )

        data["rolling_30"] = (
            data["actual_production"]
            .shift(1)
            .rolling(30)
            .mean()
        )

        data["day_of_week"] = data["record_date"].dt.dayofweek
        data["month"] = data["record_date"].dt.month
        data["day_of_year"] = data["record_date"].dt.dayofyear

        return data

    def forecast(self, historical_data, future_data, horizon_days):
        if horizon_days not in {7, 30, 90}:
            raise ValueError(
                "horizon_days must be one of 7, 30, or 90."
            )

        historical = self._create_historical_features(
            historical_data
        )

        if len(historical) < 30:
            raise ValueError(
                "At least 30 historical production records "
                "are required."
            )

        required_future_columns = [
            "record_date",
            "downtime_hours",
            "blasting_delay_hours",
            "working_hours",
            "rainfall_mm",
            "temperature_celsius",
            "soil_moisture_percent",
        ]

        missing_columns = [
            column
            for column in required_future_columns
            if column not in future_data.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Future data is missing required columns: "
                f"{missing_columns}"
            )

        future = future_data.copy()

        future["record_date"] = pd.to_datetime(
            future["record_date"]
        )

        future = future.sort_values(
            "record_date"
        ).reset_index(drop=True)

        last_historical_date = historical["record_date"].max()

        if future["record_date"].iloc[0] <= last_historical_date:
            raise ValueError(
                "Future forecast dates must be strictly after the last historical date."
            )

        if len(future) < horizon_days:
            raise ValueError(
                f"At least {horizon_days} future records "
                "are required."
            )

        future = future.iloc[:horizon_days].copy()

        history = list(
            historical["actual_production"]
            .astype(float)
        )

        results = []

        for index in range(horizon_days):
            forecast_date = future.iloc[index]["record_date"]

            lag_1 = history[-1]
            lag_7 = history[-7]
            rolling_7 = sum(history[-7:]) / 7
            rolling_30 = sum(history[-30:]) / 30

            row = future.iloc[index]

            features = {
                "downtime_hours": float(
                    row["downtime_hours"]
                ),
                "blasting_delay_hours": float(
                    row["blasting_delay_hours"]
                ),
                "working_hours": float(
                    row["working_hours"]
                ),
                "rainfall_mm": float(
                    row["rainfall_mm"]
                ),
                "temperature_celsius": float(
                    row["temperature_celsius"]
                ),
                "soil_moisture_percent": float(
                    row["soil_moisture_percent"]
                ),
                "lag_1": lag_1,
                "lag_7": lag_7,
                "rolling_7": rolling_7,
                "rolling_30": rolling_30,
                "day_of_week": forecast_date.dayofweek,
                "month": forecast_date.month,
                "day_of_year": forecast_date.timetuple().tm_yday,
            }

            prediction = self.predictor.predict(features)

            history.append(prediction)

            results.append(
                ForecastPoint(
                    date=forecast_date.date(),
                    predicted_production=prediction,
                )
            )

        return results

    def predict(
        self,
        mine_id,
        historical_data,
        future_data,
        horizon_days,
    ):
        if "mine_id" not in historical_data.columns:
            raise ValueError(
                "Historical data must contain mine_id."
            )

        mine_id = str(mine_id)

        mine_data = historical_data[
            historical_data["mine_id"].astype(str) == mine_id
        ].copy()

        if mine_data.empty:
            raise ValueError(
                f"No production data found for mine_id={mine_id}."
            )

        forecast = self.forecast(
            mine_data,
            future_data,
            horizon_days,
        )

        return ProductionForecastResult(
            mine_id=mine_id,
            horizon_days=horizon_days,
            forecast=forecast,
            model_version=self.model_version,
        )