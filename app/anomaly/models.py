from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from app.anomaly.config import (
    RANDOM_STATE,
    CONTAMINATION,
)


def create_isolation_forest(
    contamination=CONTAMINATION,
):

    return Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True,
            ),
        ),
        (
            "model",
            IsolationForest(
                n_estimators=300,
                max_samples="auto",
                contamination=contamination,
                random_state=RANDOM_STATE,
                n_jobs=-1,
            ),
        ),
    ])