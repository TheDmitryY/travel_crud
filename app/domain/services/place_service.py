from typing import List, Optional
from fastapi import HTTPException, status
from app.domain.repositories.place import PlaceRepository
from app.domain.repositories.project import ProjectRepository
from app.domain.models.place import PlaceCreate, PlaceUpdate
from app.infrastructure.database.models.place import Place
from app.domain.services.artwork_validator import validate_artwork_exists

class PlaceService:
    def __init__(self, place_repo: PlaceRepository, project_repo: ProjectRepository):
        self.place_repo = place_repo
        self.project_repo = project_repo

    async def add_place(self, project_id: int, request: PlaceCreate, user_id: int) -> Place:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID {project_id} not found."
            )
        if project.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this project."
            )

        if len(project.places) >= 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A project cannot contain more than 10 places."
            )

        existing_place = await self.place_repo.get_by_project_and_external_id(
            project_id=project_id,
            external_id=request.external_id
        )
        if existing_place:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Place with external_id '{request.external_id}' already exists in this project."
            )

        exists = await validate_artwork_exists(request.external_id)
        if not exists:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Artwork with external_id '{request.external_id}' does not exist in Art Institute of Chicago."
            )

        new_place = await self.place_repo.create(
            project_id=project_id,
            external_id=request.external_id,
            notes=request.notes,
            is_visited=request.is_visited
        )

        updated_places = await self.place_repo.get_all_by_project(project_id)
        if updated_places and all(p.is_visited for p in updated_places):
            project.is_completed = True
            await self.project_repo.update(project)

        return new_place

    async def get_places_for_project(self, project_id: int, user_id: int) -> List[Place]:
        project = await self.project_repo.get_by_id(project_id)
        if not project:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Project with ID {project_id} not found."
            )
        if project.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this project."
            )

        return await self.place_repo.get_all_by_project(project_id)

    async def get_place_by_id(self, place_id: int, user_id: int) -> Place:
        place = await self.place_repo.get_by_id(place_id)
        if not place:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Place with ID {place_id} not found."
            )

        project = await self.project_repo.get_by_id(place.project_id)
        if not project or project.user_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this place."
            )

        return place

    async def update_place(self, place_id: int, request: PlaceUpdate, user_id: int) -> Place:
        place = await self.get_place_by_id(place_id, user_id)

        if request.notes is not None:
            place.notes = request.notes
        if request.is_visited is not None:
            place.is_visited = request.is_visited

        updated_place = await self.place_repo.update(place)

        project = await self.project_repo.get_by_id(place.project_id)
        if project:
            all_places = await self.place_repo.get_all_by_project(project.id)
            if all_places and all(p.is_visited for p in all_places):
                project.is_completed = True
                await self.project_repo.update(project)

        return updated_place
