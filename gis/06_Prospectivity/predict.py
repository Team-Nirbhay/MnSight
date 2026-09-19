from datetime import datetime, timezone
from pathlib import Path
import sys

_MODULE_DIR = Path(__file__).resolve().parent
_PROJECT_ROOT = _MODULE_DIR.parents[1]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))
if str(_MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(_MODULE_DIR))

import numpy as np
import pandas as pd

from model import ProspectivityModel
from shared.mnsight_io.schemas.prospectivity import (
    ProspectivityClass,
    ProspectivityResult,
)



# Presentation thresholds for a model-derived prospectivity score.
# These are not geological standards and are not calibrated probabilities.
LOW_THRESHOLD = 33.33
HIGH_THRESHOLD = 66.67


def classify_prospectivity(score: float) -> ProspectivityClass:
    if not 0 <= score <= 100:
        raise ValueError("Prospectivity score must be between 0 and 100.")

    if score < LOW_THRESHOLD:
        return ProspectivityClass.LOW

    if score < HIGH_THRESHOLD:
        return ProspectivityClass.MEDIUM

    return ProspectivityClass.HIGH


def predict_prospectivity(
    model: ProspectivityModel,
    features: pd.DataFrame,
    grid_ids: pd.Series,
    latitudes: pd.Series,
    longitudes: pd.Series,
) -> list[ProspectivityResult]:
    if features.empty:
        raise ValueError("Prediction feature matrix is empty.")

    if not (
        len(features)
        == len(grid_ids)
        == len(latitudes)
        == len(longitudes)
    ):
        raise ValueError(
            "Features and grid metadata must have the same number of rows."
        )

    missing_features = [
        column
        for column in model.feature_columns
        if column not in features.columns
    ]

    if missing_features:
        raise ValueError(
            f"Prediction data is missing model features: {missing_features}"
        )

    X = features[model.feature_columns]

    probabilities = model.model.predict_proba(X)

    classes = list(model.model.classes_)

    if 1 not in classes:
        raise ValueError(
            "Trained model does not contain a positive class."
        )

    positive_index = classes.index(1)
    positive_probabilities = probabilities[:, positive_index]

    predictions = []

    for grid_id, latitude, longitude, probability in zip(
        grid_ids,
        latitudes,
        longitudes,
        positive_probabilities,
    ):
        # Convert the model's positive-class probability into a 0-100
        # model-derived prospectivity score. This is not a calibrated
        # probability of manganese mineralization.
        score = float(np.clip(probability * 100.0, 0.0, 100.0))

        version = getattr(model, "model_version", "mt4-v1.0.0")
        if not version or version == "rf-v1":
            version = "mt4-v1.0.0"
        predictions.append(
            ProspectivityResult(
                record_id=str(grid_id),
                latitude=float(latitude),
                longitude=float(longitude),
                prospectivity_score=round(score, 2),
                prospectivity_class=classify_prospectivity(score),
                model_version=version,
                timestamp=datetime.now(timezone.utc),
            )
        )



    return predictions