from pydantic import BaseModel
from typing import Optional

class PlaceCreate(BaseModel):
    external_id: str
    notes: Optional[str] = None
    is_visited: bool = False

class PlaceUpdate(BaseModel):
    notes: Optional[str] = None
    is_visited: Optional[bool] = None

class PlaceResponse(BaseModel):
    id: int
    external_id: str
    notes: Optional[str] = None
    is_visited: bool
    project_id: int

    class Config:
        from_attributes = True
