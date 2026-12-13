
from datetime import datetime
import math

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class SensorReadingCreate(BaseModel):
    asset_id: int = Field(gt=0)

    temperature: float = Field(ge=0, le=500)
    vibration: float = Field(ge=0, le=1000)
    pressure: float = Field(ge=0, le=10000)
    power: float = Field(ge=0, le=100000)
    runtime_hours: float = Field(ge=0)

    # Optional timestamp provided by the sensor
    recorded_at: datetime | None = None

    @field_validator(
        "temperature",
        "vibration",
        "pressure",
        "power",
        "runtime_hours",
    )
    @classmethod
    def validate_finite_values(cls, value):
        if not math.isfinite(value):
            raise ValueError(
                "Sensor values must be finite numbers"
            )
        return value

    @field_validator("recorded_at")
    @classmethod
    def validate_recorded_at(cls, value):
        if value is not None and value.tzinfo is None:
            raise ValueError(
                "recorded_at must include a timezone"
            )
        return value


class SensorReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: int
    temperature: float
    vibration: float
    pressure: float
    power: float
    runtime_hours: float
    recorded_at: datetime
    is_delayed: bool = False
