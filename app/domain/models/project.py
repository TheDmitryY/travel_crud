import datetime
from pydantic import BaseModel
from typing import List, Optional
from app.domain.models.place import PlaceCreate, PlaceResponse

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    start_data: Optional[datetime.datetime] = None
    places: Optional[List[PlaceCreate]] = []

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    start_data: Optional[datetime.datetime] = None

class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    start_data: Optional[datetime.datetime] = None
    is_completed: bool
    user_id: int
    places: List[PlaceResponse] = []

    class Config:
        from_attributes = True
