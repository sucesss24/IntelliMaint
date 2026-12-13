
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Index,
    text,
)
from sqlalchemy.sql import func

from app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)

    asset_id = Column(
        Integer,
        ForeignKey("assets.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    prediction_id = Column(
        Integer,
        ForeignKey("predictions.id", ondelete="CASCADE"),
        nullable=False
    )

    risk_level = Column(String(20), nullable=False)

    message = Column(String(255), nullable=False)

    status = Column(
        String(30),
        default="Open",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    resolved_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    # Allow only one active alert per asset.
    __table_args__ = (
        Index(
            "uq_alerts_one_active_per_asset",
            "asset_id",
            unique=True,
            postgresql_where=text(
                "status IN ('Open', 'Acknowledged')"
            )
        ),
    )
