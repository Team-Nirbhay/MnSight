from pathlib import Path
import pandas as pd
from xgboost import XGBRegressor


MODEL_PATH = (
    Path(__file__).resolve().parent / "production_xgboost.json"
)


FEATURES = [
    "downtime_hours",
    "blasting_delay_hours",
    "working_hours",
    "rainfall_mm",
    "temperature_celsius",
    "soil_moisture_percent",
    "lag_1",
    "lag_7",
    "rolling_7",
    "rolling_30",
    "day_of_week",
    "month",
    "day_of_year",
]


class XGBoostProductionPredictor:
    def __init__(self, model_path=MODEL_PATH):
        self.model_path = Path(model_path)
        self.model = XGBRegressor()
        self.model.load_model(self.model_path)

    def predict(self, features):
        missing_features = [
            feature for feature in FEATURES
            if feature not in features
        ]

        if missing_features:
            raise ValueError(
                f"Missing required features: {missing_features}"
            )

        input_data = pd.DataFrame(
            [{feature: features[feature] for feature in FEATURES}]
        )

        prediction = float(self.model.predict(input_data)[0])

        return max(0.0, prediction)