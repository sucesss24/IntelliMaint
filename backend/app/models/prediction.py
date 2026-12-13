
from sqlalchemy import Column, Integer, Float, String, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(Integer, primary_key=True, index=True)

    asset_id = Column(
        Integer,
        ForeignKey("assets.id"),
        nullable=False
    )

    failure_probability = Column(Float, nullable=False)
    health_score = Column(Float, nullable=False)
    risk_level = Column(String(20), nullable=False)

    remaining_useful_life_hours = Column(Float, nullable=True)
    remaining_useful_life_days = Column(Float, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
