
from fastapi import APIRouter, Depends, HTTPException

from app.schemas.prediction import SensorReadings

from app.services.prediction_service import (
    get_prediction_service,
    ModelUnavailableError,
    PredictionService,
)

from app.services.maintenance_recommendation import (
    MaintenanceRecommendationService,
)

router = APIRouter(
    prefix="/api/predictions",
    tags=["Predictions"]
)


@router.post("/predict")
def predict_asset_health(
    readings: SensorReadings,
    service: PredictionService = Depends(get_prediction_service),
):
    try:
        # Generate ML prediction, SHAP explanation and RUL
        sensor_data = readings.model_dump()
        prediction = service.predict(sensor_data)

    except ModelUnavailableError:
        raise HTTPException(
            status_code=503,
            detail="Prediction model is currently unavailable"
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    # Generate an LLM-based maintenance recommendation
    try:
        recommendation_service = MaintenanceRecommendationService()

        recommendation = recommendation_service.generate_recommendation(
            readings=sensor_data,
            prediction=prediction,
            asset_name="Industrial Asset",
        )

        prediction["maintenance_recommendation"] = recommendation

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Maintenance recommendation service is temporarily unavailable"
        )

    return {
        "message": "Prediction and maintenance recommendation generated successfully",
        "prediction": prediction
    }
