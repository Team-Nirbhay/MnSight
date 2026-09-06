import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate_predictions(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("Actual and predicted values must have the same length.")

    if len(actual) == 0:
        raise ValueError("At least one prediction is required.")

    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    r2 = r2_score(actual, predicted)

    return {
        "mae": float(mae),
        "rmse": float(rmse),
        "r2": float(r2),
    }
