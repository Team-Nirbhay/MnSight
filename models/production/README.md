# MnSight Production Forecasting

## Overview

This module predicts manganese production using an XGBoost regression model.

The model uses historical production information together with operational
and environmental factors to estimate production for future dates.

The production forecasting pipeline supports 7-day, 30-day, and 90-day
forecast horizons.

## Mine

The current validated mine identifier is:

- `M01` — Bharveli–Awalajhari pilot mine, Balaghat, Madhya Pradesh

No other mine IDs are currently validated by this module.

## Production Unit

The production forecast display unit is:

**tonnes/day**

This applies to:

- `predicted_production` — predicted production in tonnes/day

The `target`, `shortfall`, `shortfall %`, and `risk` values remain unavailable until the backend provides an authoritative horizon-specific target. The frontend must not derive a target from the 150,000 TPA annual capacity benchmark.

## Dataset

Processed dataset:

`data/processed/balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx`

Sheet:

`Clean_Dataset`

The processed dataset contains 1000 daily records from Balaghat MOIL.

### Target

- `actual_production` — actual manganese production in tonnes

### Features

The model uses the following features:

- `downtime_hours`
- `blasting_delay_hours`
- `working_hours`
- `rainfall_mm`
- `temperature_celsius`
- `soil_moisture_percent`
- `lag_1`
- `lag_7`
- `rolling_7`
- `rolling_30`
- `day_of_week`
- `month`
- `day_of_year`

## Dataset Provenance

The model uses the processed dataset provided in:

`data/processed/balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx`

The filename indicates that a 50% zero-adjustment preprocessing step was
applied during dataset preparation.

The exact transformation represented by the 50% zero-adjustment should be
treated as preprocessing provenance and should not be inferred from the
filename alone.

The production forecasting module consumes the processed dataset as
provided and does not perform an additional zero-adjustment during
forecasting.

## Model

Algorithm:

**XGBoost Regressor**

Model version:

`xgb-v1`

Main parameters:

- `n_estimators = 500`
- `learning_rate = 0.03`
- `max_depth = 5`
- `min_child_weight = 3`
- `subsample = 0.8`
- `colsample_bytree = 0.8`
- `random_state = 42`

Saved model:

`models/production/production_xgboost.json`

## Training Method

The data is split chronologically:

- 80% — training data
- 20% — testing data

A chronological split is used because production forecasting is a
time-series problem. Future records must not be used to train the model
before testing.

## Forecast Horizons

The production forecasting module supports:

- 7 days
- 30 days
- 90 days

The existing `ProductionForecastResult` schema restricts
`horizon_days` to these values.

## Future Forecast Inputs

For actual future forecasting, the backend/data layer must supply the
following inputs for each future date:

- `record_date`
- `downtime_hours`
- `blasting_delay_hours`
- `working_hours`
- `rainfall_mm`
- `temperature_celsius`
- `soil_moisture_percent`

The ML module does not generate future operational or environmental inputs.

These values are expected to come from authoritative operational and
environmental data sources connected through the backend/data layer.

Examples of source responsibilities include:

- Equipment/production systems → downtime and working-hour information
- Blasting/operations systems → blasting delay information
- Weather forecast data → rainfall and temperature
- Environmental/forecast data → soil moisture

These external integrations are not part of the current ML module.

## Recursive Future Features

The model also requires historical production-derived features:

- `lag_1`
- `lag_7`
- `rolling_7`
- `rolling_30`

These features are generated internally by `ProductionForecaster`.

For a future date:

- `lag_1` = most recent production value
- `lag_7` = production value seven positions earlier
- `rolling_7` = mean of the previous seven production values
- `rolling_30` = mean of the previous thirty production values

The rolling features use only values available before the prediction date.

During multi-day forecasting, predictions are generated sequentially.

After each prediction, the predicted production value is appended to the
production history and can be used to calculate recursive lag and rolling
features for subsequent forecast dates.

Therefore, the backend does not need to calculate these four features
itself.

## Backtesting

The current 7-day, 30-day, and 90-day forecast tests use historical
dataset-tail backtesting.

For each horizon, the final N records of the processed dataset are withheld
from the historical production sequence and supplied as future operational
and environmental inputs.

This validates:

- forecast generation
- forecast length
- forecast dates
- recursive feature generation
- integration with the forecasting pipeline

Because the records are already known historical observations, these tests
are **backtests**, not validation on genuinely unknown future operational
or weather conditions.

## Production Forecast Output

The forecasting module returns the existing shared
`ProductionForecastResult` structure.

Example:

```json
{
  "schema_version": "1.0",
  "mine_id": "M01",
  "horizon_days": 7,
  "forecast": [
    {
      "date": "2026-09-20",
      "predicted_production": 4721.73
    },
    {
      "date": "2026-09-21",
      "predicted_production": 3700.40
    },
    {
      "date": "2026-09-22",
      "predicted_production": 4306.81
    },
    {
      "date": "2026-09-23",
      "predicted_production": 4516.18
    },
    {
      "date": "2026-09-24",
      "predicted_production": 4461.34
    },
    {
      "date": "2026-09-25",
      "predicted_production": 4359.76
    },
    {
      "date": "2026-09-26",
      "predicted_production": 3945.82
    }
  ],
  "model_version": "xgb-v1"
}