
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from sqlalchemy import UniqueConstraint

from app.database import Base


class WorkOrder(Base):
    __tablename__ = "work_orders"

    id = Column(Integer, primary_key=True, index=True)

    asset_id = Column(
        Integer,
        ForeignKey("assets.id"),
        nullable=False
    )
    alert_id = Column(
    Integer,
    ForeignKey("alerts.id", ondelete="SET NULL"),
    nullable=True,
    unique=True
)

    assigned_to = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    title = Column(String(150), nullable=False)

    description = Column(Text, nullable=True)

    # Technician maintenance record
    work_performed = Column(Text, nullable=True)

    priority = Column(String(20), default="Medium", nullable=False)

    status = Column(String(30), default="Pending", nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationship with Asset
    asset = relationship(
        "Asset",
        back_populates="work_orders"
    )
