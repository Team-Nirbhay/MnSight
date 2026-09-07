# MnSight Production Forecasting

## Overview

This module predicts future manganese production using an XGBoost regression model.

The model uses historical production information together with operational and environmental factors to estimate production for future days.

## Dataset

Dataset:

`balaghat_moil_ml_training_dataset_500_50pct_zero_adjusted_again.xlsx`

The dataset contains 1000 daily records from Balaghat MOIL.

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

## Model

Algorithm:

**XGBoost Regressor**

Main parameters:

- `n_estimators = 500`
- `learning_rate = 0.03`
- `max_depth = 5`
- `min_child_weight = 3`
- `subsample = 0.8`
- `colsample_bytree = 0.8`
- `random_state = 42`

## Training Method

The data is split chronologically:

- 80% — training data
- 20% — testing data

A chronological split is used because production forecasting is a time-series problem. Future records must not be used to train the model before testing.

## Model Performance

Test-set performance:

| Metric | Result |
|---|---:|
| MAE | 157.39 tonnes |
| RMSE | 191.85 tonnes |
| R² | 0.8278 |

### Interpretation

The model achieved an R² score of **0.8278**, meaning it explains approximately **82.78% of the variation in production** on the held-out test data.

MAE of **157.39 tonnes** means that the model's predictions were off by about 157 tonnes on average on the test set.

## Files

### `train_xgboost.py`

Trains the XGBoost production forecasting model using the cleaned dataset.

### `xgboost_predictor.py`

Loads the trained XGBoost model and provides predictions.

### `forecast.py`

Provides the production forecasting logic for 7, 30, or 90 day horizons.

### `production_xgboost.json`

Saved trained XGBoost model.

### `evaluate.py`

Contains model evaluation functions.

## Training the Model

Run from the project root:

```bash
python -m models.production.train_xgboost