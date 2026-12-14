
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.auth.permissions import require_roles
from app.database import get_db
from app.models import Asset, Prediction, WorkOrder, Alert
from app.schemas.assets import AssetCreate, AssetResponse
from app.schemas.prediction import SensorReadings

from app.services.prediction_service import (
    get_prediction_service,
    ModelUnavailableError,
)

from app.services.maintenance_recommendation import (
    MaintenanceRecommendationService,
)

from app.services.websocket_manager import manager


router = APIRouter(prefix="/api/assets", tags=["Assets"])


# Create a new asset

# Create a new asset
@router.post("/", response_model=AssetResponse, status_code=201)
def create_asset(
    asset_data: AssetCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager")
    )
):
    try:
        asset = Asset(**asset_data.model_dump())

        db.add(asset)
        db.commit()
        db.refresh(asset)

        # Notify connected dashboard clients
        background_tasks.add_task(
            manager.broadcast,
            {
                "event": "asset_created",
                "asset_id": asset.id,
                "asset_name": asset.name,
                "asset_type": asset.asset_type,
                "status": asset.status,
            }
        )

        return asset

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Asset could not be created due to a database conflict"
        )


# Get all active assets
@router.get("/", response_model=list[AssetResponse])
def get_assets(
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager", "Technician")
    )
):
    return (
        db.query(Asset)
        .filter(Asset.status == "active")
        .order_by(Asset.id.desc())
        .all()
    )


# Get a specific asset
@router.get("/{asset_id}", response_model=AssetResponse)
def get_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager", "Technician")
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

    return asset


# Soft delete an asset (Admin only)
@router.delete("/{asset_id}")
def delete_asset(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("Admin"))
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Asset not found"
        )

    if asset.status == "inactive":
        raise HTTPException(
            status_code=400,
            detail="Asset is already inactive"
        )

    asset.status = "inactive"

    try:
        db.commit()
        db.refresh(asset)

        return {
            "message": "Asset deactivated successfully",
            "asset_id": asset.id,
            "asset_name": asset.name,
            "status": asset.status
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not deactivate asset"
        )


# Generate and save asset-specific ML + AI prediction
@router.post("/{asset_id}/predict")
def predict_and_save_asset(
    asset_id: int,
    readings: SensorReadings,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager")
    )
):
    asset = db.query(Asset).filter(
        Asset.id == asset_id,
        Asset.status == "active"
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Active asset not found"
        )

    sensor_data = readings.model_dump()

    # Generate ML prediction, SHAP explanation and RUL
    try:
        service = get_prediction_service()
        result = service.predict(sensor_data)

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

    # Include actual asset details in the Gemini prompt
    asset_description = (
        f"{asset.name}, type: {asset.asset_type}, "
        f"location: {asset.location}, "
        f"make: {asset.make or 'Not specified'}, "
        f"model: {asset.model_number or 'Not specified'}"
    )

    # Generate LLM maintenance recommendation
    try:
        recommendation_service = MaintenanceRecommendationService()

        recommendation = (
            recommendation_service.generate_recommendation(
                readings=sensor_data,
                prediction=result,
                asset_name=asset_description,
            )
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Maintenance recommendation service is temporarily unavailable"
        )

    # Save prediction and create or update maintenance alert
    try:
        prediction = Prediction(
            asset_id=asset_id,
            failure_probability=result["failure_probability"],
            health_score=result["health_score"],
            risk_level=result["risk_level"],
            remaining_useful_life_hours=(
                result["remaining_useful_life_hours"]
            ),
            remaining_useful_life_days=(
                result["remaining_useful_life_days"]
            ),
        )

        db.add(prediction)
        db.flush()

        # Create or update an alert when failure is predicted
        if result["failure_predicted"]:

            active_alert = (
                db.query(Alert)
                .filter(
                    Alert.asset_id == asset_id,
                    Alert.status.in_(
                        ["Open", "Acknowledged"]
                    )
                )
                .first()
            )

            message = (
                "Immediate maintenance inspection required"
                if result["risk_level"].lower() == "high"
                else "Schedule preventive maintenance"
            )

            if active_alert:
                active_alert.prediction_id = prediction.id
                active_alert.risk_level = result["risk_level"]
                active_alert.message = message

            else:
                alert = Alert(
                    asset_id=asset_id,
                    prediction_id=prediction.id,
                    risk_level=result["risk_level"],
                    message=message,
                    status="Open"
                )

                db.add(alert)

        db.commit()
        db.refresh(prediction)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save asset prediction or maintenance alert"
        )

    # Broadcast prediction event to connected dashboard clients
    background_tasks.add_task(
        manager.broadcast,
        {
            "event": "prediction_created",
            "asset_id": asset.id,
            "asset_name": asset.name,
            "prediction_id": prediction.id,
            "health_score": prediction.health_score,
            "failure_probability": prediction.failure_probability,
            "risk_level": prediction.risk_level,
        }
    )

    result["maintenance_recommendation"] = recommendation

    return {
        "message": "Asset prediction and AI recommendation generated successfully",
        "asset_id": asset.id,
        "asset_name": asset.name,
        "prediction_id": prediction.id,
        "prediction": result
    }


# Get prediction history for an asset
@router.get("/{asset_id}/predictions")
def get_asset_predictions(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager", "Technician")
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

    predictions = (
        db.query(Prediction)
        .filter(Prediction.asset_id == asset_id)
        .order_by(Prediction.id.desc())
        .all()
    )

    return {
        "asset_name": asset.name,
        "total_predictions": len(predictions),
        "predictions": [
            {
                "id": p.id,
                "failure_probability": p.failure_probability,
                "health_score": p.health_score,
                "risk_level": p.risk_level,
                "remaining_useful_life_hours": (
                    p.remaining_useful_life_hours
                ),
                "remaining_useful_life_days": (
                    p.remaining_useful_life_days
                ),
                "created_at": p.created_at
            }
            for p in predictions
        ]
    }


# Get maintenance history for an asset
@router.get("/{asset_id}/maintenance-history")
def get_asset_maintenance_history(
    asset_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(
        require_roles("Admin", "Maintenance Manager", "Technician")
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

    work_orders = (
        db.query(WorkOrder)
        .filter(
            WorkOrder.asset_id == asset_id,
            WorkOrder.status == "Completed"
        )
        .order_by(WorkOrder.completed_at.desc())
        .all()
    )

    return {
        "asset_id": asset.id,
        "asset_name": asset.name,
        "total_completed_maintenance": len(work_orders),
        "maintenance_history": [
            {
                "work_order_id": order.id,
                "title": order.title,
                "description": order.description,
                "work_performed": order.work_performed,
                "assigned_to": order.assigned_to,
                "priority": order.priority,
                "completed_at": order.completed_at
            }
            for order in work_orders
        ]
    }
