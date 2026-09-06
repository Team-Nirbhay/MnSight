from datetime import timedelta
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from shared.mnsight_io.schemas.forecast import (
    ForecastPoint,
    ProductionForecastResult,
)


class ProductionForecaster:
    def __init__(self, model_version="rf-v1"):
        self.model_version = model_version
        self.model = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            n_jobs=-1
        )
        self.is_trained = False

    def _create_features(self, df):
        data = df.copy()
        data["timestamp"] = pd.to_datetime(data["timestamp"])
        data = data.sort_values("timestamp")

        data["lag_1"] = data["production"].shift(1)
        data["lag_7"] = data["production"].shift(7)
        data["rolling_7"] = data["production"].shift(1).rolling(7).mean()
        data["day_of_week"] = data["timestamp"].dt.dayofweek
        data["month"] = data["timestamp"].dt.month
        data["day_of_year"] = data["timestamp"].dt.dayofyear

        return data

    def train(self, df):
        data = self._create_features(df)

        features = [
            "lag_1",
            "lag_7",
            "rolling_7",
            "day_of_week",
            "month",
            "day_of_year",
        ]

        data = data.dropna(subset=features + ["production"])

        if len(data) < 14:
            raise ValueError(
                "At least 14 historical production records are required."
            )

        X = data[features]
        y = data["production"]

        self.model.fit(X, y)
        self.is_trained = True

    def forecast(self, df, horizon_days):
        if horizon_days not in {7, 30, 90}:
            raise ValueError("horizon_days must be one of 7, 30, or 90.")

        if not self.is_trained:
            raise ValueError("Model must be trained before forecasting.")

        data = df.copy()
        data["timestamp"] = pd.to_datetime(data["timestamp"])
        data = data.sort_values("timestamp")

        history = list(data["production"].astype(float))
        last_date = data["timestamp"].iloc[-1].date()

        results = []

        for day in range(1, horizon_days + 1):
            forecast_date = last_date + timedelta(days=day)

            lag_1 = history[-1]
            lag_7 = history[-7] if len(history) >= 7 else history[0]
            rolling_7 = sum(history[-7:]) / min(7, len(history))

            features = pd.DataFrame(
                [{
                    "lag_1": lag_1,
                    "lag_7": lag_7,
                    "rolling_7": rolling_7,
                    "day_of_week": forecast_date.weekday(),
                    "month": forecast_date.month,
                    "day_of_year": forecast_date.timetuple().tm_yday,
                }]
            )

            prediction = float(self.model.predict(features)[0])
            prediction = max(0.0, prediction)

            history.append(prediction)

            results.append(
                ForecastPoint(
                    date=forecast_date,
                    predicted_production=prediction
                )
            )

        return results

    def predict(self, mine_id, df, horizon_days):
        if "mine_id" not in df.columns:
            raise ValueError("Input data must contain mine_id.")

        if mine_id not in df["mine_id"].astype(str).unique():
            raise ValueError(f"No production data found for mine_id={mine_id}.")

        mine_data = df[
            df["mine_id"].astype(str) == str(mine_id)
        ].copy()

        if mine_data.empty:
            raise ValueError("No data available for the requested mine.")

        self.train(mine_data)
        forecast = self.forecast(mine_data, horizon_days)

        return ProductionForecastResult(
            mine_id=str(mine_id),
            horizon_days=horizon_days,
            forecast=forecast,
            model_version=self.model_version
        )
