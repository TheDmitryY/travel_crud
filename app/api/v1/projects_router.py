from fastapi import APIRouter, Depends, status
from typing import List
from app.domain.entities.response import APIResponse
from app.domain.models.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.domain.models.place import PlaceCreate, PlaceResponse
from app.domain.services.project_service import ProjectService
from app.domain.services.place_service import PlaceService
from app.infrastructure.dependecies.services import get_project_service, get_place_service
from app.infrastructure.dependecies.auth import get_current_user
from app.infrastructure.database.models.users import User

router = APIRouter(prefix="/projects", tags=["projects"])

@router.post("", status_code=status.HTTP_201_CREATED)
async def create_project(
    request: ProjectCreate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(get_current_user)
):
    project = await project_service.create_project(request, current_user.id)
    data = ProjectResponse.model_validate(project)
    return APIResponse.success_response(data=data, status_code=status.HTTP_201_CREATED)

@router.get("")
async def get_projects(
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(get_current_user)
):
    projects = await project_service.get_all_projects(current_user.id)
    data = [ProjectResponse.model_validate(p) for p in projects]
    return APIResponse.success_response(data=data)

@router.get("/{id}")
async def get_project(
    id: int,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(get_current_user)
):
    project = await project_service.get_project(id, current_user.id)
    data = ProjectResponse.model_validate(project)
    return APIResponse.success_response(data=data)

@router.put("/{id}")
async def update_project(
    id: int,
    request: ProjectUpdate,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(get_current_user)
):
    project = await project_service.update_project(id, request, current_user.id)
    data = ProjectResponse.model_validate(project)
    return APIResponse.success_response(data=data)

@router.delete("/{id}")
async def delete_project(
    id: int,
    project_service: ProjectService = Depends(get_project_service),
    current_user: User = Depends(get_current_user)
):
    await project_service.delete_project(id, current_user.id)
    return APIResponse.success_response(data={"message": f"Project {id} deleted successfully."})

@router.post("/{project_id}/places", status_code=status.HTTP_201_CREATED)
async def add_place_to_project(
    project_id: int,
    request: PlaceCreate,
    place_service: PlaceService = Depends(get_place_service),
    current_user: User = Depends(get_current_user)
):
    place = await place_service.add_place(project_id, request, current_user.id)
    data = PlaceResponse.model_validate(place)
    return APIResponse.success_response(data=data, status_code=status.HTTP_201_CREATED)

@router.get("/{project_id}/places")
async def get_project_places(
    project_id: int,
    place_service: PlaceService = Depends(get_place_service),
    current_user: User = Depends(get_current_user)
):
    places = await place_service.get_places_for_project(project_id, current_user.id)
    data = [PlaceResponse.model_validate(p) for p in places]
    return APIResponse.success_response(data=data)
