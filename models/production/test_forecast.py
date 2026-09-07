import pandas as pd

from models.production.forecast import ProductionForecaster

DATA_PATH = (
    "data/processed/"
    "balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx"
)

df = pd.read_excel(
    DATA_PATH,
    sheet_name="Clean_Dataset"
)

df["record_date"] = pd.to_datetime(df["record_date"])
df = df.sort_values("record_date").reset_index(drop=True)

print("=" * 60)
print("MnSight - XGBoost Production Forecast Test")
print("=" * 60)

while True:
    try:
        horizon_days = int(
            input("\nEnter forecast horizon (7, 30, or 90): ")
        )

        if horizon_days in {7, 30, 90}:
            break

        print("Please enter only 7, 30, or 90.")

    except ValueError:
        print("Please enter a valid number.")

historical_data = df.iloc[:-horizon_days].copy()
future_data = df.iloc[-horizon_days:].copy()

forecaster = ProductionForecaster()

forecast = forecaster.forecast(
    historical_data=historical_data,
    future_data=future_data,
    horizon_days=horizon_days
)

print()
print("=" * 60)
print(f"{horizon_days}-DAY FORECAST")
print("=" * 60)

for point in forecast:
    print(
        f"{point.date} -> "
        f"{point.predicted_production:.2f} tonnes"
    )

print("=" * 60)
print("Forecast test completed successfully")
print("=" * 60)