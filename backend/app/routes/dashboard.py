
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session, aliased
from sqlalchemy import func, desc

from app.database import get_db
from app.models import Asset, Prediction, WorkOrder
from app.routes.auth import get_current_user

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


# Dashboard summary
@router.get("/summary")
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    total_assets = db.query(
        func.count(Asset.id)
    ).scalar() or 0

    total_predictions = db.query(
        func.count(Prediction.id)
    ).scalar() or 0

    risk_counts = (
        db.query(
            Prediction.risk_level,
            func.count(Prediction.id)
        )
        .group_by(Prediction.risk_level)
        .all()
    )

    risk_summary = {
        "high": 0,
        "medium": 0,
        "low": 0
    }

    for risk_level, count in risk_counts:
        if risk_level and risk_level.lower() in risk_summary:
            risk_summary[risk_level.lower()] = count

    average_health = (
    get_latest_predictions(db)
    .with_entities(func.avg(Prediction.health_score))
    .scalar()
)
    return {
        "total_assets": total_assets,
        "total_predictions": total_predictions,
        "risk_summary": risk_summary,
        "average_health_score": round(float(average_health), 2)
        if average_health is not None else 0
    }


# Latest prediction for every asset
def get_latest_predictions(db: Session):
    latest_subquery = (
        db.query(
            Prediction.asset_id,
            func.max(Prediction.id).label("latest_id")
        )
        .group_by(Prediction.asset_id)
        .subquery()
    )

    return (
        db.query(Prediction, Asset)
        .join(
            latest_subquery,
            Prediction.id == latest_subquery.c.latest_id
        )
        .join(Asset, Asset.id == Prediction.asset_id)
    )


# Asset health distribution
@router.get("/health-distribution")
def get_health_distribution(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    latest_predictions = get_latest_predictions(db).all()

    distribution = {
        "good": 0,
        "watch": 0,
        "critical": 0,
        "no_prediction": 0
    }

    for prediction, asset in latest_predictions:
        if prediction.health_score >= 80:
            distribution["good"] += 1
        elif prediction.health_score >= 50:
            distribution["watch"] += 1
        else:
            distribution["critical"] += 1

    predicted_asset_count = len(latest_predictions)

    distribution["no_prediction"] = max(
        0,
        (db.query(func.count(Asset.id)).scalar() or 0)
        - predicted_asset_count
    )

    return distribution


# Health trend
@router.get("/health-trend")
def get_health_trend(
    limit: int = 30,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    limit = max(1, min(limit, 100))

    latest_predictions = (
        db.query(
            Prediction.id,
            Prediction.asset_id,
            Asset.name.label("asset_name"),
            Prediction.health_score,
            Prediction.created_at
        )
        .join(Asset, Asset.id == Prediction.asset_id)
        .order_by(Prediction.created_at.desc())
        .limit(limit)
        .all()
    )

    return {
        "total_records": len(latest_predictions),
        "health_trend": [
            {
                "prediction_id": row.id,
                "asset_id": row.asset_id,
                "asset_name": row.asset_name,
                "health_score": row.health_score,
                "recorded_at": row.created_at
            }
            for row in reversed(latest_predictions)
        ]
    }


# Upcoming predicted failures
@router.get("/upcoming-failures")
def get_upcoming_failures(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    limit = max(1, min(limit, 50))

    latest_predictions = get_latest_predictions(db)

    failures = (
        latest_predictions
        .filter(Prediction.failure_probability >= 0.3)
        .order_by(
            desc(Prediction.failure_probability),
            Prediction.remaining_useful_life_hours.asc()
        )
        .limit(limit)
        .all()
    )

    return {
        "total_upcoming_failures": len(failures),
        "upcoming_failures": [
            {
                "asset_id": asset.id,
                "asset_name": asset.name,
                "risk_level": prediction.risk_level,
                "failure_probability": prediction.failure_probability,
                "health_score": prediction.health_score,
                "remaining_useful_life_hours":
                    prediction.remaining_useful_life_hours,
                "remaining_useful_life_days":
                    prediction.remaining_useful_life_days,
                "predicted_at": prediction.created_at
            }
            for prediction, asset in failures
        ]
    }


# Open work orders
@router.get("/open-work-orders")
def get_open_work_orders(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    work_orders = (
        db.query(WorkOrder, Asset)
        .join(Asset, WorkOrder.asset_id == Asset.id)
        .filter(
            WorkOrder.status.in_(["Pending", "In Progress"])
        )
        .order_by(WorkOrder.created_at.desc())
        .all()
    )

    return {
        "total_open_work_orders": len(work_orders),
        "open_work_orders": [
            {
                "id": work_order.id,
                "asset_id": work_order.asset_id,
                "asset_name": asset.name,
                "title": work_order.title,
                "assigned_to": work_order.assigned_to,
                "priority": work_order.priority,
                "status": work_order.status,
                "created_at": work_order.created_at
            }
            for work_order, asset in work_orders
        ]
    }
