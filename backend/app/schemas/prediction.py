
from pydantic import BaseModel, Field, ConfigDict


class SensorReadings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    temperature: float = Field(ge=0, le=200, allow_inf_nan=False)
    vibration: float = Field(ge=0, le=100, allow_inf_nan=False)
    pressure: float = Field(ge=0, le=200, allow_inf_nan=False)
    power: float = Field(ge=0, le=200, allow_inf_nan=False)
    runtime_hours: float = Field(ge=0, allow_inf_nan=False)

class AssetPredictionRequest(SensorReadings):
    asset_id: int = Field(gt=0)
