from pathlib import Path

import pandas as pd
from xgboost import XGBRegressor

from models.production.evaluate import evaluate_predictions


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx"
)

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "production"
    / "production_xgboost.json"
)


def create_features(df):
    data = df.copy()

    data["record_date"] = pd.to_datetime(data["record_date"])
    data = data.sort_values("record_date").reset_index(drop=True)

    # Historical production features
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

    # Calendar features
    data["day_of_week"] = data["record_date"].dt.dayofweek
    data["month"] = data["record_date"].dt.month
    data["day_of_year"] = data["record_date"].dt.dayofyear

    return data


def main():
    print("=" * 60)
    print("MnSight - XGBoost Production Forecasting")
    print("=" * 60)

    # 1. Load dataset
    print("\n[1] Loading dataset...")

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found:\n{DATA_PATH}"
        )

    df = pd.read_excel(DATA_PATH)

    print(f"Rows: {len(df)}")
    print(f"Columns: {len(df.columns)}")

    # 2. Feature engineering
    print("\n[2] Creating forecasting features...")

    data = create_features(df)

    features = [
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

    target = "actual_production"

    data = data.dropna(
        subset=features + [target]
    ).reset_index(drop=True)

    print(f"Rows after feature engineering: {len(data)}")

    # 3. Chronological train/test split
    print("\n[3] Splitting data chronologically...")

    split_index = int(len(data) * 0.80)

    train_data = data.iloc[:split_index].copy()
    test_data = data.iloc[split_index:].copy()

    X_train = train_data[features]
    y_train = train_data[target]

    X_test = test_data[features]
    y_test = test_data[target]

    print(f"Training rows: {len(train_data)}")
    print(f"Testing rows:  {len(test_data)}")

    print(
        f"Training period: "
        f"{train_data['record_date'].min().date()} "
        f"to "
        f"{train_data['record_date'].max().date()}"
    )

    print(
        f"Testing period:  "
        f"{test_data['record_date'].min().date()} "
        f"to "
        f"{test_data['record_date'].max().date()}"
    )

    # 4. Create XGBoost model
    print("\n[4] Creating XGBoost model...")

    model = XGBRegressor(
        n_estimators=500,
        learning_rate=0.03,
        max_depth=5,
        min_child_weight=3,
        subsample=0.8,
        colsample_bytree=0.8,
        objective="reg:squarederror",
        random_state=42,
        n_jobs=-1,
    )

    # 5. Train
    print("\n[5] Training XGBoost...")

    model.fit(
        X_train,
        y_train
    )

    print("Training completed.")

    # 6. Predict
    print("\n[6] Making test predictions...")

    predictions = model.predict(X_test)
    predictions = predictions.clip(min=0)

    # 7. Evaluate
    print("\n[7] Evaluating model...")

    metrics = evaluate_predictions(
        y_test.to_numpy(),
        predictions
    )

    print("\nModel Performance")
    print("-" * 30)
    print(f"MAE  : {metrics['mae']:.2f} tonnes")
    print(f"RMSE : {metrics['rmse']:.2f} tonnes")
    print(f"R²   : {metrics['r2']:.4f}")
    print(f"R² Percentage: {metrics['r2'] * 100:.2f}%")

    # 8. Feature importance
    print("\n[8] Feature importance")
    print("-" * 30)

    importance = pd.Series(
        model.feature_importances_,
        index=features
    ).sort_values(ascending=False)

    for feature, score in importance.items():
        print(f"{feature:25s}: {score:.4f}")

    # 9. Save model
    print("\n[9] Saving model...")

    MODEL_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    model.save_model(MODEL_PATH)

    print(f"Model saved to:")
    print(MODEL_PATH)

    print("\n" + "=" * 60)
    print("XGBoost training completed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    main()