
from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional


class WorkOrderCreate(BaseModel):
    asset_id: int = Field(gt=0)
    assigned_to: Optional[int] = Field(default=None, gt=0)
    title: str = Field(min_length=3, max_length=150)
    description: Optional[str] = None
    priority: str = Field(
        default="Medium",
        pattern="^(Low|Medium|High|Critical)$"
    )


class WorkOrderStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(Pending|In Progress|Completed)$"
    )
    work_performed: Optional[str] = Field(
        default=None,
        max_length=5000
    )


class WorkOrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: int
    assigned_to: Optional[int]
    title: str
    description: Optional[str]
    work_performed: Optional[str]
    priority: str
    status: str
    created_at: datetime
    completed_at: Optional[datetime]
class AlertWorkOrderCreate(BaseModel):
    assigned_to: Optional[int] = Field(
        default=None,
        gt=0
    )
