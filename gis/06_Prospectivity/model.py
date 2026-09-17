from dataclasses import dataclass

import pandas as pd
from sklearn.ensemble import RandomForestClassifier


@dataclass
class ProspectivityModel:
    model: RandomForestClassifier
    feature_columns: list[str]
    model_version: str


DEFAULT_MODEL_VERSION = "rf-v1"


def train_random_forest(
    X: pd.DataFrame,
    y: pd.Series,
    model_version: str = DEFAULT_MODEL_VERSION,
) -> ProspectivityModel:
    if X.empty:
        raise ValueError("Training feature matrix is empty.")

    if len(X) != len(y):
        raise ValueError(
            "Training features and labels must have the same number of rows."
        )

    if y.nunique() < 2:
        raise ValueError(
            "Random Forest training requires both positive and negative classes."
        )

    model = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced",
        n_jobs=-1,
    )

    model.fit(X, y)

    return ProspectivityModel(
        model=model,
        feature_columns=list(X.columns),
        model_version=model_version,
    )