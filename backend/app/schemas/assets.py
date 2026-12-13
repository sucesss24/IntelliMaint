
from datetime import datetime, date

from pydantic import BaseModel, Field, ConfigDict, field_validator


class AssetCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    asset_type: str = Field(min_length=2, max_length=100)
    location: str = Field(min_length=2, max_length=200)

    # Additional asset information
    make: str | None = Field(default=None, max_length=100)
    model_number: str | None = Field(default=None, max_length=100)
    installation_date: date | None = None

    @field_validator("name", "asset_type", "location")
    @classmethod
    def validate_text_fields(cls, value: str) -> str:
        value = value.strip()

        if len(value) < 2:
            raise ValueError("Field must contain at least 2 characters")

        return value


class AssetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    asset_type: str
    location: str
    status: str
    make: str | None = None
    model_number: str | None = None
    installation_date: date | None = None
    created_at: datetime
