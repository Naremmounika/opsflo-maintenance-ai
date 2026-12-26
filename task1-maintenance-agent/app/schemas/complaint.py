
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class EquipmentCategory(str, Enum):
    ELECTRICAL = "Electrical"
    MECHANICAL = "Mechanical"
    SENSOR = "Sensor"
    UNKNOWN = "Unknown"


class ComplaintPriority(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"


class ComplaintCreate(BaseModel):
    description: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="Natural-language equipment maintenance complaint",
    )


class ComplaintClassification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: EquipmentCategory
    priority: ComplaintPriority
    reasoning: str = Field(min_length=5, max_length=500)


class ComplaintResponse(BaseModel):
    id: int
    description: str
    category: EquipmentCategory
    priority: ComplaintPriority
    reasoning: str
    created_at: str
