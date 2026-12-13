
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.models import Alert, Asset, WorkOrder, User
from app.schemas.work_order import AlertWorkOrderCreate
from app.auth.permissions import require_roles

router = APIRouter(
    prefix="/api/alerts",
    tags=["Maintenance Alerts"]
)


# View maintenance alerts
@router.get("/")
def get_maintenance_alerts(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(
        "Admin", "Maintenance Manager", "Technician"
    ))
):
    alerts = (
        db.query(Alert, Asset)
        .join(Asset, Alert.asset_id == Asset.id)
        .order_by(Alert.created_at.desc())
        .all()
    )

    result = []

    for alert, asset in alerts:
        work_order_id = (
            db.query(WorkOrder.id)
            .filter(WorkOrder.alert_id == alert.id)
            .scalar()
        )

        result.append({
            "id": alert.id,
            "asset_id": alert.asset_id,
            "asset_name": asset.name,
            "prediction_id": alert.prediction_id,
            "work_order_id": work_order_id,
            "risk_level": alert.risk_level,
            "message": alert.message,
            "status": alert.status,
            "created_at": alert.created_at,
            "resolved_at": alert.resolved_at
        })

    return {
        "total_alerts": len(result),
        "alerts": result
    }


# Acknowledge an open alert
@router.patch("/{alert_id}/acknowledge")
def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(
        "Admin", "Maintenance Manager"
    ))
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    if alert.status != "Open":
        raise HTTPException(
            status_code=400,
            detail="Only open alerts can be acknowledged"
        )

    alert.status = "Acknowledged"

    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert acknowledged successfully",
        "alert_id": alert.id,
        "status": alert.status
    }


# Resolve an open or acknowledged alert
@router.patch("/{alert_id}/resolve")
def resolve_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(
        "Admin", "Maintenance Manager"
    ))
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    if alert.status not in ("Open", "Acknowledged"):
        raise HTTPException(
            status_code=400,
            detail="Alert is already resolved"
        )

    alert.status = "Resolved"
    alert.resolved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert resolved successfully",
        "alert_id": alert.id,
        "status": alert.status,
        "resolved_at": alert.resolved_at
    }


# Create a work order from an alert
@router.post("/{alert_id}/work-order", status_code=201)
def create_work_order_from_alert(
    alert_id: int,
    request: AlertWorkOrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(
        "Admin", "Maintenance Manager"
    ))
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    if alert.status not in ("Open", "Acknowledged"):
        raise HTTPException(
            status_code=400,
            detail="Cannot create a work order from a resolved alert"
        )

    existing_order = db.query(WorkOrder).filter(
        WorkOrder.alert_id == alert_id
    ).first()

    if existing_order:
        raise HTTPException(
            status_code=409,
            detail=f"Work order {existing_order.id} already exists for this alert"
        )

    asset = db.query(Asset).filter(
        Asset.id == alert.asset_id
    ).first()

    if not asset:
        raise HTTPException(
            status_code=404,
            detail="Associated asset not found"
        )

    assigned_to = request.assigned_to

    if assigned_to is not None:
        technician = db.query(User).filter(
            User.id == assigned_to
        ).first()

        if not technician or technician.role != "Technician":
            raise HTTPException(
                status_code=400,
                detail="Assigned user must have the Technician role"
            )

    # Convert alert risk level into work-order priority
    priority_mapping = {
        "low": "Low",
        "medium": "Medium",
        "high": "High"
    }

    priority = priority_mapping.get(
        (alert.risk_level or "").lower(),
        "High"
    )

    work_order = WorkOrder(
        asset_id=alert.asset_id,
        alert_id=alert.id,
        assigned_to=assigned_to,
        title=f"Maintenance required: {asset.name}",
        description=alert.message,
        priority=priority,
        status="Pending"
    )

    try:
        db.add(work_order)
        db.commit()
        db.refresh(work_order)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A work order already exists for this alert"
        )

    return {
        "message": "Work order created from alert successfully",
        "alert_id": alert.id,
        "work_order_id": work_order.id,
        "asset_id": work_order.asset_id,
        "assigned_to": work_order.assigned_to,
        "priority": work_order.priority,
        "status": work_order.status
    }
