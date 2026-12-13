
import math
from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
import shap

ML_DIR = Path(__file__).resolve().parent.parent / "ml"

FAILURE_THRESHOLD = 0.30


class ModelUnavailableError(RuntimeError):
    """The model files could not be loaded."""


class PredictionService:
    def __init__(
        self,
        model,
        feature_names,
        rul_model,
        rul_feature_names
    ):
        self._model = model
        self.feature_names = list(feature_names)

        self._rul_model = rul_model
        self.rul_feature_names = list(rul_feature_names)

        self._failure_index = list(model.classes_).index(1)

        if self.feature_names != self.rul_feature_names:
            raise ValueError("Classifier and RUL features do not match")

        self._explainer = shap.TreeExplainer(model)

    def predict(self, readings: dict[str, float]) -> dict:

        if set(readings) != set(self.feature_names):
            raise ValueError(
                f"Expected exactly these features: {self.feature_names}"
            )

        if not all(
            isinstance(v, (int, float)) and math.isfinite(v)
            for v in readings.values()
        ):
            raise ValueError("Sensor values must be finite numbers")

        frame = pd.DataFrame(
            [readings],
            columns=self.feature_names
        )

        # Predict failure probability
        probability = float(
            self._model.predict_proba(frame)[0][self._failure_index]
        )

        # Predict remaining useful life
        rul_hours = float(self._rul_model.predict(frame)[0])
        rul_hours = max(0.0, rul_hours)

        # Apply selected failure classification threshold
        failure_predicted = probability >= FAILURE_THRESHOLD

        # Risk categorization
        if probability >= 0.7:
            risk = "high"
        elif probability >= FAILURE_THRESHOLD:
            risk = "medium"
        else:
            risk = "low"

        # Explain this individual prediction using SHAP
        shap_values = self._explainer.shap_values(frame)

        if isinstance(shap_values, list):
            contributions = shap_values[self._failure_index][0]
        elif len(shap_values.shape) == 3:
            contributions = shap_values[0, :, self._failure_index]
        else:
            contributions = shap_values[0]

        explanation = []

        for feature, contribution in zip(
            self.feature_names,
            contributions
        ):
            value = readings[feature]

            explanation.append({
                "sensor": feature,
                "reading": float(value),
                "contribution": round(float(contribution), 4),
                "effect": (
                    "increases_failure_risk"
                    if contribution > 0
                    else "decreases_failure_risk"
                    if contribution < 0
                    else "no_significant_effect"
                )
            })

        # Sort explanations by contribution magnitude
        explanation.sort(
            key=lambda item: abs(item["contribution"]),
            reverse=True
        )

        return {
            "failure_probability": round(probability, 4),
            "failure_threshold": FAILURE_THRESHOLD,
            "failure_predicted": failure_predicted,
            "health_score": round((1 - probability) * 100, 1),
            "risk_level": risk,
            "remaining_useful_life_hours": round(rul_hours, 1),
            "remaining_useful_life_days": round(rul_hours / 24, 1),
            "rul_model_basis": "synthetic_training_data",
            "prediction_explanation": explanation
        }


@lru_cache(maxsize=1)
def get_prediction_service() -> PredictionService:

    try:
        model = joblib.load(ML_DIR / "asset_failure_model.pkl")
        features = joblib.load(ML_DIR / "feature_names.pkl")

        rul_model = joblib.load(ML_DIR / "asset_rul_model.pkl")
        rul_features = joblib.load(ML_DIR / "rul_feature_names.pkl")

        return PredictionService(
            model,
            features,
            rul_model,
            rul_features
        )

    except Exception as exc:
        raise ModelUnavailableError(
            "Could not load the prediction models"
        ) from exc
