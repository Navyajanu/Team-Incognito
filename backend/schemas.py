from typing import Literal, Optional

from pydantic import BaseModel, Field


class TelemetryIn(BaseModel):
    temperature_c: float = Field(..., ge=0, le=60)
    ph: float = Field(..., ge=0, le=14)
    flow_ml_min: Optional[float] = Field(default=None, ge=0, le=1000)
    dissolved_oxygen_mg_l: Optional[float] = Field(default=None, ge=0, le=30)
    pressure_kpa: Optional[float] = Field(default=None, ge=0, le=500)
    source: str = "manual_or_simulated"


class ControlIn(BaseModel):
    action: Literal["ON", "OFF"]
    duration_seconds: int = Field(default=5, ge=1, le=30)


class ExperimentIn(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    cell_or_tissue_model: str = Field(default="cell-free validation")
    notes: str = ""
