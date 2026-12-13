
from app.database import Base, engine

# Import all models so SQLAlchemy registers their tables.
from app.models import (
    Asset,
    Prediction,
    User,
    WorkOrder,
    SensorReading,
    Alert,
)


def initialize_database():
    """Create database tables that do not already exist."""
    Base.metadata.create_all(bind=engine)
    print("Database schema initialized successfully.")


if __name__ == "__main__":
    initialize_database()
