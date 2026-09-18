from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from models.production.forecast import ProductionForecaster
from api.database.models import ProductionForecastModel
from src.models import DataSource


DATASET_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "processed"
    / "balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx"
)


def generate_and_store_forecast(
    db: Session,
    mine_id: str = "SIM-MINE-A",
    horizon_days: int = 7,
):
    """
    Run the existing XGBoost production model and store
    MODEL_DERIVED forecast results in PostgreSQL.
    """

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"ML dataset not found: {DATASET_PATH}"
        )

    df = pd.read_excel(DATASET_PATH)

    # This dataset represents the pilot mine.
    df["mine_id"] = mine_id

    historical = df.iloc[:-horizon_days].copy()
    future = df.iloc[-horizon_days:].copy()

    forecaster = ProductionForecaster()

    result = forecaster.predict(
        mine_id=mine_id,
        historical_data=historical,
        future_data=future,
        horizon_days=horizon_days,
    )

    for point in result.forecast:
        record = ProductionForecastModel(
            mine_id=mine_id,
            forecast_date=point.date,
            predicted_tonnage=point.predicted_production,
            lower_bound_tonnage=None,
            upper_bound_tonnage=None,
            model_name="XGBoost Production Forecaster",
            model_version=result.model_version,
            confidence=None,
            data_source=DataSource.MODEL_DERIVED,
        )

        db.add(record)

    db.commit()
