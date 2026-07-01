from fastapi import APIRouter, Depends, status
from app.domain.entities.response import APIResponse
from app.domain.models.place import PlaceResponse, PlaceUpdate
from app.domain.services.place_service import PlaceService
from app.infrastructure.dependecies.services import get_place_service
from app.infrastructure.dependecies.auth import get_current_user
from app.infrastructure.database.models.users import User

router = APIRouter(prefix="/places", tags=["places"])

@router.get("/{place_id}")
async def get_place(
    place_id: int,
    place_service: PlaceService = Depends(get_place_service),
    current_user: User = Depends(get_current_user)
):
    place = await place_service.get_place_by_id(place_id, current_user.id)
    data = PlaceResponse.model_validate(place)
    return APIResponse.success_response(data=data)

@router.patch("/{place_id}")
async def update_place(
    place_id: int,
    request: PlaceUpdate,
    place_service: PlaceService = Depends(get_place_service),
    current_user: User = Depends(get_current_user)
):
    place = await place_service.update_place(place_id, request, current_user.id)
    data = PlaceResponse.model_validate(place)
    return APIResponse.success_response(data=data)
