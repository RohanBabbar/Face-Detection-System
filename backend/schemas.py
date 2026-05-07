from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class ROIBase(BaseModel):
    x_min: float = Field(..., description="Minimum X coordinate of the bounding box")
    y_min: float = Field(..., description="Minimum Y coordinate of the bounding box")
    width: float = Field(..., description="Width of the bounding box")
    height: float = Field(..., description="Height of the bounding box")

class ROICreate(ROIBase):
    frame_id: int

class ROIResponse(ROIBase):
    id: int
    frame_id: int
    timestamp: datetime

    class Config:
        from_attributes = True
