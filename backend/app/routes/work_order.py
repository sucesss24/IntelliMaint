
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import WorkOrder, Asset, User
from app.schemas.work_order import (
    WorkOrderCreate,
    WorkOrderStatusUpdate,
    WorkOrderResponse,
)
from app.auth.permissions import require_roles

router = APIRouter(
    prefix="/api/work-orders",
    tags=["Work Orders"]
)


# Create work order - Admin and Maintenance Manager
@router.post("/", response_model=WorkOrderResponse, status_code=201)
def create_work_order(
    data: WorkOrderCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles("Admin", "Maintenance Manager"))
):
    asset = db.query(Asset).filter(Asset.id == data.asset_id).first()

    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    if data.assigned_to is not None:
        technician = db.query(User).filter(
            User.id == data.assigned_to
        ).first()

        if not technician:
            raise HTTPException(
                status_code=404,
                detail="Assigned user not found"
            )

        if technician.role != "Technician":
            raise HTTPException(
                status_code=400,
                detail="Work orders can only be assigned to technicians"
            )

    work_order = WorkOrder(**data.model_dump())

    db.add(work_order)
    db.commit()
    db.refresh(work_order)

    return work_order


# Get work orders
@router.get("/", response_model=list[WorkOrderResponse])
def get_work_orders(
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(
        "Admin", "Maintenance Manager", "Technician"
    ))
):
    query = db.query(WorkOrder)

    if current_user.role == "Technician":
        query = query.filter(
            WorkOrder.assigned_to == current_user.id
        )

    return query.order_by(WorkOrder.id.desc()).all()


# Update work order status and maintenance record
@router.patch("/{work_order_id}/status", response_model=WorkOrderResponse)
def update_work_order_status(
    work_order_id: int,
    data: WorkOrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user=Depends(require_roles(
        "Admin", "Maintenance Manager", "Technician"
    ))
):
    work_order = db.query(WorkOrder).filter(
        WorkOrder.id == work_order_id
    ).first()

    if not work_order:
        raise HTTPException(
            status_code=404,
            detail="Work order not found"
        )

    if current_user.role == "Technician":
        if work_order.assigned_to != current_user.id:
            raise HTTPException(
                status_code=403,
                detail="You can only update work orders assigned to you"
            )

    # Prevent changes after completion
    if work_order.status == "Completed":
        raise HTTPException(
            status_code=400,
            detail="Completed work orders cannot be modified"
        )

    # Validate status transitions
    allowed_transitions = {
        "Pending": ["In Progress"],
        "In Progress": ["Completed"],
    }

    if data.status not in allowed_transitions.get(work_order.status, []):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status transition from {work_order.status} to {data.status}"
        )

    # Require maintenance details before completion
    if data.status == "Completed" and not data.work_performed:
        raise HTTPException(
            status_code=400,
            detail="Please provide work_performed before completing the work order"
        )

    if data.work_performed is not None:
        work_order.work_performed = data.work_performed

    work_order.status = data.status

    if data.status == "Completed":
        work_order.completed_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(work_order)

    return work_order
