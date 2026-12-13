
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from app.database import Base


from sqlalchemy import Column, Integer, String, DateTime, Date
from sqlalchemy.sql import func
from app.database import Base


from sqlalchemy import Column, Integer, String, DateTime, Date
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


class Asset(Base):
    __tablename__ = "assets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    asset_type = Column(String(100), nullable=False)
    location = Column(String(200), nullable=False)
    status = Column(String(20), default="active", nullable=False)

    make = Column(String(100), nullable=True)
    model_number = Column(String(100), nullable=True)
    installation_date = Column(Date, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    work_orders = relationship(
        "WorkOrder",
        back_populates="asset"
    )
