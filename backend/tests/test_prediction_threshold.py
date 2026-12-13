
import numpy as np

from app.services.prediction_service import (
    PredictionService,
    FAILURE_THRESHOLD,
)


# --------------------------------------------------
# MOCK CLASSIFIER
# --------------------------------------------------

class FakeClassifier:

    classes_ = np.array([0, 1])

    def __init__(self, probability):
        self.probability = probability

    def predict_proba(self, frame):
        return np.array([
            [1 - self.probability, self.probability]
        ])


# --------------------------------------------------
# MOCK RUL MODEL
# --------------------------------------------------

class FakeRULModel:

    def predict(self, frame):
        return np.array([2400.0])


# --------------------------------------------------
# MOCK SHAP EXPLAINER
# --------------------------------------------------

class FakeExplainer:

    def shap_values(self, frame):
        return np.zeros((1, 5))


# --------------------------------------------------
# TEST DATA
# --------------------------------------------------

SAMPLE_READINGS = {
    "temperature": 75.0,
    "vibration": 8.0,
    "pressure": 80.0,
    "power": 70.0,
    "runtime_hours": 12000.0,
}


# --------------------------------------------------
# CREATE TEST SERVICE WITHOUT SHAP INITIALIZATION
# --------------------------------------------------

def create_test_service(probability):

    service = PredictionService.__new__(PredictionService)

    service._model = FakeClassifier(probability)

    service.feature_names = [
        "temperature",
        "vibration",
        "pressure",
        "power",
        "runtime_hours",
    ]

    service._rul_model = FakeRULModel()

    service.rul_feature_names = [
        "temperature",
        "vibration",
        "pressure",
        "power",
        "runtime_hours",
    ]

    service._failure_index = 1
    service._explainer = FakeExplainer()

    return service


# --------------------------------------------------
# FAILURE THRESHOLD TESTS
# --------------------------------------------------

def test_failure_below_threshold():

    service = create_test_service(0.29)

    result = service.predict(SAMPLE_READINGS)

    assert result["failure_probability"] == 0.29
    assert result["failure_threshold"] == FAILURE_THRESHOLD
    assert result["failure_predicted"] is False
    assert result["risk_level"] == "low"


def test_failure_exactly_at_threshold():

    service = create_test_service(0.30)

    result = service.predict(SAMPLE_READINGS)

    assert result["failure_probability"] == 0.30
    assert result["failure_predicted"] is True
    assert result["risk_level"] == "medium"


def test_failure_above_threshold():

    service = create_test_service(0.45)

    result = service.predict(SAMPLE_READINGS)

    assert result["failure_predicted"] is True
    assert result["risk_level"] == "medium"


def test_high_risk_classification():

    service = create_test_service(0.75)

    result = service.predict(SAMPLE_READINGS)

    assert result["failure_predicted"] is True
    assert result["risk_level"] == "high"


# --------------------------------------------------
# HEALTH SCORE TEST
# --------------------------------------------------

def test_prediction_probability_and_health_score():

    service = create_test_service(0.40)

    result = service.predict(SAMPLE_READINGS)

    assert result["failure_probability"] == 0.40
    assert result["health_score"] == 60.0


# --------------------------------------------------
# REMAINING USEFUL LIFE TEST
# --------------------------------------------------

def test_prediction_includes_rul():

    service = create_test_service(0.40)

    result = service.predict(SAMPLE_READINGS)

    assert result["remaining_useful_life_hours"] == 2400.0
    assert result["remaining_useful_life_days"] == 100.0

    assert (
        result["rul_model_basis"]
        == "synthetic_training_data"
    )


# --------------------------------------------------
# SHAP EXPLANATION TEST
# --------------------------------------------------

def test_prediction_includes_sensor_explanations():

    service = create_test_service(0.40)

    result = service.predict(SAMPLE_READINGS)

    explanations = result["prediction_explanation"]

    assert len(explanations) == 5

    sensor_names = {
        item["sensor"]
        for item in explanations
    }

    assert sensor_names == set(SAMPLE_READINGS.keys())


# --------------------------------------------------
# INPUT VALIDATION TESTS
# --------------------------------------------------

def test_prediction_rejects_missing_features():

    service = create_test_service(0.40)

    invalid_readings = SAMPLE_READINGS.copy()
    invalid_readings.pop("temperature")

    try:
        service.predict(invalid_readings)
        assert False, "Expected ValueError"

    except ValueError as exc:
        assert "Expected exactly these features" in str(exc)


def test_prediction_rejects_non_finite_values():

    service = create_test_service(0.40)

    invalid_readings = SAMPLE_READINGS.copy()
    invalid_readings["temperature"] = float("nan")

    try:
        service.predict(invalid_readings)
        assert False, "Expected ValueError"

    except ValueError as exc:
        assert "finite numbers" in str(exc)
