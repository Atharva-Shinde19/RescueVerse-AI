from pydantic import BaseModel, Field
from datetime import datetime

class MissionCreate(BaseModel):
    mission_code: str = Field(min_length=3, max_length=40)
    name: str
    location: str
    team: str = "Unassigned"
    status: str = "Active"
    priority: str = "Medium"

class MissionOut(BaseModel):
    id: int
    mission_code: str
    name: str
    location: str
    team: str
    status: str
    priority: str
    progress: int
    victims_detected: int
    created_at: datetime
    model_config = {"from_attributes": True}
