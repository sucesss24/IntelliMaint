
from typing import Literal
import logging

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth.permissions import require_roles
from app.database import get_db
from app.models import Asset, SensorReading, Prediction, Alert
from app.services.prediction_service import (
    get_prediction_service,
    ModelUnavailableError,
)
from app.simulator.sensor_simulator import SensorSimulator

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/simulator",
    tags=["Sensor Simulator"]
)


class SimulationRequest(BaseModel):
    asset_id: int = Field(gt=0)
    mode: Literal["normal", "degrading"] = "normal"
    count: int = Field(default=5, ge=1, le=50)
    start_sequence: int = Field(default=0, ge=0)


@router.post("/generate", status_code=201)
def generate_sensor_readings(
    request: SimulationRequest,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager", "Technician")
    )
):
    asset = db.query(Asset).filter(
        Asset.id == request.asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    try:
        service = get_prediction_service()

        # Continue runtime from the latest available sensor reading.
        latest_reading = (
            db.query(SensorReading)
            .filter(SensorReading.asset_id == request.asset_id)
            .order_by(SensorReading.recorded_at.desc())
            .first()
        )

        base_runtime = (
            latest_reading.runtime_hours
            if latest_reading
            else 2500.0
        )

        generated_records = []

        for index in range(request.count):
            sequence = request.start_sequence + index

            sensor_values = SensorSimulator.generate_reading(
                mode=request.mode,
                sequence=sequence,
                base_runtime_hours=base_runtime
            )

            result = service.predict(sensor_values)

            # Save sensor reading.
            reading = SensorReading(
                asset_id=request.asset_id,
                **sensor_values
            )
            db.add(reading)

            # Save AI prediction.
            prediction = Prediction(
                asset_id=request.asset_id,
                failure_probability=result["failure_probability"],
                health_score=result["health_score"],
                risk_level=result["risk_level"],
                remaining_useful_life_hours=result[
                    "remaining_useful_life_hours"
                ],
                remaining_useful_life_days=result[
                    "remaining_useful_life_days"
                ]
            )
            db.add(prediction)
            db.flush()

            # Create or update an active alert using the selected threshold.
            if result["failure_predicted"]:

                active_alert = (
                    db.query(Alert)
                    .filter(
                        Alert.asset_id == request.asset_id,
                        Alert.status.in_(["Open", "Acknowledged"])
                    )
                    .first()
                )

                message = (
                    "Immediate maintenance inspection required"
                    if result["risk_level"] == "high"
                    else "Schedule preventive maintenance"
                )

                if active_alert:
                    active_alert.prediction_id = prediction.id
                    active_alert.risk_level = result["risk_level"]
                    active_alert.message = message
                else:
                    db.add(
                        Alert(
                            asset_id=request.asset_id,
                            prediction_id=prediction.id,
                            risk_level=result["risk_level"],
                            message=message,
                            status="Open"
                        )
                    )

            generated_records.append({
                "sensor_reading": sensor_values,
                "prediction": result
            })

        db.commit()

        return {
            "message": "Sensor simulation completed successfully",
            "asset_id": request.asset_id,
            "asset_name": asset.name,
            "mode": request.mode,
            "generated_count": len(generated_records),
            "records": generated_records
        }

    except ModelUnavailableError:
        db.rollback()
        logger.exception("Prediction model unavailable")
        raise HTTPException(
            status_code=503,
            detail="AI prediction model is currently unavailable"
        )

    except ValueError as exc:
        db.rollback()
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception:
        db.rollback()
        logger.exception("Sensor simulation failed")
        raise HTTPException(
            status_code=500,
            detail="Could not generate simulated sensor readings"
        )
