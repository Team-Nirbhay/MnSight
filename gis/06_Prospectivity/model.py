from dataclasses import dataclass
from pathlib import Path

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


def save_model(model: ProspectivityModel, path: Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    import joblib

    joblib.dump(model, path)
    return path


def load_model(path: Path) -> ProspectivityModel:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Model artifact not found: {path}")
    import joblib

    loaded = joblib.load(path)
    if not isinstance(loaded, ProspectivityModel):
        raise TypeError(f"Loaded object is not a ProspectivityModel: {type(loaded)}")
    return loaded