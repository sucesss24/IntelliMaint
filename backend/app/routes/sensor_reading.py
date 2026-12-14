
import logging
import csv
import io

from datetime import datetime, timezone, timedelta

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Query,
    UploadFile,
    File,
)

from sqlalchemy.orm import Session

from app.auth.permissions import require_roles
from app.database import get_db

from app.models import (
    Asset,
    SensorReading,
    Prediction,
    Alert,
)

from app.schemas.sensor_reading import (
    SensorReadingCreate,
    SensorReadingResponse,
)

from app.services.prediction_service import (
    get_prediction_service,
    ModelUnavailableError,
)

from app.services.websocket_manager import manager


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/sensor-readings",
    tags=["Sensor Readings"]
)

DELAY_THRESHOLD = timedelta(minutes=15)


def is_delayed_reading(recorded_at, received_at):
    if recorded_at is None:
        return False

    if recorded_at.tzinfo is None:
        recorded_at = recorded_at.replace(
            tzinfo=timezone.utc
        )

    if received_at.tzinfo is None:
        received_at = received_at.replace(
            tzinfo=timezone.utc
        )

    return (
        received_at - recorded_at
    ) > DELAY_THRESHOLD


def create_sensor_response(reading, received_at):
    return {
        "id": reading.id,
        "asset_id": reading.asset_id,
        "temperature": reading.temperature,
        "vibration": reading.vibration,
        "pressure": reading.pressure,
        "power": reading.power,
        "runtime_hours": reading.runtime_hours,
        "recorded_at": reading.recorded_at,
        "is_delayed": is_delayed_reading(
            reading.recorded_at,
            received_at
        ),
    }


# Record sensor reading and generate AI prediction
@router.post(
    "/",
    response_model=SensorReadingResponse,
    status_code=201
)
def create_sensor_reading(
    reading_data: SensorReadingCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(
            "Admin",
            "Maintenance Manager",
            "Technician"
        )
    )
):
    received_at = datetime.now(timezone.utc)

    asset = db.query(Asset).filter(
        Asset.id == reading_data.asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    try:
        readings = {
            "temperature": reading_data.temperature,
            "vibration": reading_data.vibration,
            "pressure": reading_data.pressure,
            "power": reading_data.power,
            "runtime_hours": reading_data.runtime_hours,
        }

        service = get_prediction_service()
        result = service.predict(readings)

        # Save sensor reading
        reading = SensorReading(
            **reading_data.model_dump(
                exclude_none=True
            )
        )

        db.add(reading)

        # Save prediction including RUL
        prediction = Prediction(
            asset_id=reading_data.asset_id,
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

        # Create or update maintenance alert
        if result["failure_predicted"]:

            active_alert = (
                db.query(Alert)
                .filter(
                    Alert.asset_id == reading_data.asset_id,
                    Alert.status.in_(
                        ["Open", "Acknowledged"]
                    )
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

                logger.info(
                    "Updated alert %s for asset %s",
                    active_alert.id,
                    reading_data.asset_id
                )

            else:
                alert = Alert(
                    asset_id=reading_data.asset_id,
                    prediction_id=prediction.id,
                    risk_level=result["risk_level"],
                    message=message,
                    status="Open"
                )

                db.add(alert)

                logger.info(
                    "Created maintenance alert for asset %s",
                    reading_data.asset_id
                )

        # Commit database transaction
        db.commit()
        db.refresh(reading)

        # Broadcast only after successful commit
        background_tasks.add_task(
            manager.broadcast,
            {
                "event": "sensor_reading_created",
                "reading_id": reading.id,
                "asset_id": reading.asset_id,
                "prediction_id": prediction.id,
                "risk_level": result["risk_level"],
                "health_score": result["health_score"],
                "failure_probability": result[
                    "failure_probability"
                ],
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat(),
            }
        )

        return create_sensor_response(
            reading,
            received_at
        )

    except ModelUnavailableError:
        db.rollback()
        logger.exception(
            "AI prediction model unavailable"
        )

        raise HTTPException(
            status_code=503,
            detail="AI prediction model is currently unavailable"
        )

    except ValueError as exc:
        db.rollback()
        logger.exception(
            "Invalid sensor reading or prediction input"
        )

        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )

    except Exception:
        db.rollback()
        logger.exception(
            "Sensor reading / prediction / alert creation failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Could not save sensor reading and generate prediction"
        )


# Upload multiple sensor readings through CSV
@router.post("/upload-csv")
async def upload_sensor_readings_csv(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(
            "Admin",
            "Maintenance Manager",
            "Technician"
        )
    )
):
    required_columns = {
        "asset_id",
        "temperature",
        "vibration",
        "pressure",
        "power",
        "runtime_hours",
    }

    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV file"
        )

    try:
        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded CSV file is empty"
            )

        if len(contents) > 5 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="CSV file must not exceed 5 MB"
            )

        text_content = contents.decode("utf-8-sig")

        reader = csv.DictReader(
            io.StringIO(text_content)
        )

        if not reader.fieldnames:
            raise HTTPException(
                status_code=400,
                detail="CSV file has no header row"
            )

        reader.fieldnames = [
            name.strip() if name else ""
            for name in reader.fieldnames
        ]

        if not required_columns.issubset(
            set(reader.fieldnames)
        ):
            missing = sorted(
                required_columns - set(reader.fieldnames)
            )

            raise HTTPException(
                status_code=400,
                detail=f"Missing CSV columns: {', '.join(missing)}"
            )

        success_count = 0
        failed_rows = []
        delayed_rows = []
        total_rows = 0

        service = get_prediction_service()

        for row_number, row in enumerate(reader, start=2):
            total_rows += 1

            if total_rows > 500:
                raise HTTPException(
                    status_code=400,
                    detail="Maximum 500 sensor readings allowed per CSV"
                )

            received_at = datetime.now(timezone.utc)

            try:
                if None in row:
                    raise ValueError(
                        "Row contains more values than the CSV headers"
                    )

                # Skip completely empty rows
                if not row or all(
                    value is None or not value.strip()
                    for value in row.values()
                ):
                    total_rows -= 1
                    continue

                # Validate row using Pydantic
                reading_data = SensorReadingCreate.model_validate(
                    {
                        key.strip(): value.strip()
                        if isinstance(value, str)
                        else value
                        for key, value in row.items()
                    }
                )

                # Check asset existence
                asset = db.query(Asset).filter(
                    Asset.id == reading_data.asset_id
                ).first()

                if not asset:
                    raise ValueError(
                        f"Asset ID {reading_data.asset_id} not found"
                    )

                readings = {
                    "temperature": reading_data.temperature,
                    "vibration": reading_data.vibration,
                    "pressure": reading_data.pressure,
                    "power": reading_data.power,
                    "runtime_hours": reading_data.runtime_hours,
                }

                # Generate AI prediction
                result = service.predict(readings)

                # Save sensor reading
                sensor_reading = SensorReading(
                    **reading_data.model_dump(
                        exclude_none=True
                    )
                )

                db.add(sensor_reading)

                # Save prediction
                prediction = Prediction(
                    asset_id=reading_data.asset_id,
                    failure_probability=result["failure_probability"],
                    health_score=result["health_score"],
                    risk_level=result["risk_level"],
                    remaining_useful_life_hours=result[
                        "remaining_useful_life_hours"
                    ],
                    remaining_useful_life_days=result[
                        "remaining_useful_life_days"
                    ],
                )

                db.add(prediction)
                db.flush()

                # Create or update maintenance alert
                if result["failure_predicted"]:

                    active_alert = (
                        db.query(Alert)
                        .filter(
                            Alert.asset_id == reading_data.asset_id,
                            Alert.status.in_(
                                ["Open", "Acknowledged"]
                            )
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
                                asset_id=reading_data.asset_id,
                                prediction_id=prediction.id,
                                risk_level=result["risk_level"],
                                message=message,
                                status="Open",
                            )
                        )

                # Commit each valid CSV row
                db.commit()
                db.refresh(sensor_reading)

                success_count += 1

                # Report delayed CSV rows
                if is_delayed_reading(
                    sensor_reading.recorded_at,
                    received_at
                ):
                    delayed_rows.append({
                        "row": row_number,
                        "asset_id": reading_data.asset_id,
                        "recorded_at": str(
                            sensor_reading.recorded_at
                        ),
                    })

            except ModelUnavailableError:
                db.rollback()
                logger.exception(
                    "Prediction model unavailable"
                )

                raise HTTPException(
                    status_code=503,
                    detail="AI prediction model is unavailable"
                )

            except Exception as exc:
                db.rollback()

                logger.warning(
                    "CSV row %s rejected: %s",
                    row_number,
                    str(exc)
                )

                failed_rows.append({
                    "row": row_number,
                    "error": str(exc),
                })

        # Broadcast one summary event after CSV processing
        if success_count > 0 and background_tasks is not None:
            background_tasks.add_task(
                manager.broadcast,
                {
                    "event": "sensor_csv_uploaded",
                    "filename": file.filename,
                    "successful_rows": success_count,
                    "failed_rows_count": len(failed_rows),
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                }
            )

        return {
            "message": "CSV processing completed",
            "filename": file.filename,
            "total_rows": total_rows,
            "successful_rows": success_count,
            "failed_rows_count": len(failed_rows),
            "delayed_rows_count": len(delayed_rows),
            "delayed_rows": delayed_rows,
            "failed_rows": failed_rows,
        }

    except HTTPException:
        db.rollback()
        raise

    except UnicodeDecodeError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="CSV must use UTF-8 encoding"
        )

    except csv.Error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Invalid CSV file format"
        )

    except Exception:
        db.rollback()
        logger.exception("CSV upload failed")

        raise HTTPException(
            status_code=500,
            detail="Could not process CSV upload"
        )

    finally:
        await file.close()


# Get sensor reading history for an asset
@router.get(
    "/assets/{asset_id}",
    response_model=list[SensorReadingResponse]
)
def get_sensor_readings(
    asset_id: int,
    limit: int = Query(
        default=100,
        ge=1,
        le=500
    ),
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles(
            "Admin",
            "Maintenance Manager",
            "Technician"
        )
    )
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    readings = (
        db.query(SensorReading)
        .filter(SensorReading.asset_id == asset_id)
        .order_by(SensorReading.recorded_at.desc())
        .limit(limit)
        .all()
    )

    return [
        {
            "id": reading.id,
            "asset_id": reading.asset_id,
            "temperature": reading.temperature,
            "vibration": reading.vibration,
            "pressure": reading.pressure,
            "power": reading.power,
            "runtime_hours": reading.runtime_hours,
            "recorded_at": reading.recorded_at,
            "is_delayed": is_delayed_reading(
                reading.recorded_at,
                datetime.now(timezone.utc)
            ),
        }
        for reading in readings
    ]
