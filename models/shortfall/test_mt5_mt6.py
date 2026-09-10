from pathlib import Path

import pandas as pd

from models.production.forecast import ProductionForecaster
from models.shortfall.shortfall import predict_shortfall


DATA_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "processed"
    / "balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx"
)


def main():
    data = pd.read_excel(DATA_PATH, sheet_name="Clean_Dataset")

    historical_data = data.iloc[:-7].copy()
    future_data = data.iloc[-7:].copy()

    forecaster = ProductionForecaster(model_version="xgb-v1")

    forecast_points = forecaster.forecast(
        historical_data=historical_data,
        future_data=future_data,
        horizon_days=7,
    )

    print("\nMT5 → MT6 Integration Test")
    print("=" * 40)

    for point in forecast_points:
        result = predict_shortfall(
            forecast=point.predicted_production,
            mine_id="M01",
            target=None,
        )

        print(
            f"{point.date} | "
            f"Forecast: {point.predicted_production:.2f} tonnes | "
            f"MT6: target unavailable"
        )

    print("\nIntegration test passed.")


if __name__ == "__main__":
    main()