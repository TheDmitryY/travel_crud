import datetime
from typing import List, Optional
from fastapi import HTTPException, status
from app.domain.repositories.project import ProjectRepository
from app.domain.repositories.place import PlaceRepository
from app.domain.models.project import ProjectCreate, ProjectUpdate
from app.infrastructure.database.models.project import Project
from app.domain.services.artwork_validator import validate_artwork_exists

class ProjectService:
    def __init__(self, project_repo: ProjectRepository, place_repo: PlaceRepository):
        self.project_repo = project_repo
        self.place_repo = place_repo

    async def create_project(self, request: ProjectCreate, user_id: int) -> Project:
        if request.places and len(request.places) > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A project cannot contain more than 10 places."
            )

        if request.places:
            seen_external_ids = set()
            for place_in in request.places:
                if place_in.external_id in seen_external_ids:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Duplicate external_id '{place_in.external_id}' in request."
                    )
                seen_external_ids.add(place_in.external_id)

            for place_in in request.places:
                exists = await validate_artwork_exists(place_in.external_id)
                if not exists:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Artwork with external_id '{place_in.external_id}' does not exist in Art Institute of Chicago."
                    )

        project = await self.project_repo.create(
            name=request.name,
            description=request.description,
            start_data=request.start_data,
            user_id=user_id
        )

        if request.places:
            for place_in in request.places:
                await self.place_repo.create(
                    project_id=project.id,
                    external_id=place_in.external_id,
                    notes=place_in.notes,
                    is_visited=place_in.is_visited
                )

            all_visited = all(p.is_visited for p in request.places)
            if all_visited:
                project.is_completed = True
                await self.project_repo.update(project)

        return await self.project_repo.get_by_id(project.id)

    async def get_project(self, project_id: int, user_id: int) -> Project:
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
        return project

    async def get_all_projects(self, user_id: int) -> List[Project]:
        return await self.project_repo.get_all_by_user(user_id)

    async def update_project(self, project_id: int, request: ProjectUpdate, user_id: int) -> Project:
        project = await self.get_project(project_id, user_id)
        
        if request.name is not None:
            project.name = request.name
        if request.description is not None:
            project.description = request.description
        if request.start_data is not None:
            project.start_data = request.start_data

        return await self.project_repo.update(project)

    async def delete_project(self, project_id: int, user_id: int) -> None:
        project = await self.get_project(project_id, user_id)
        
        if any(place.is_visited for place in project.places):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot delete project because it contains visited places."
            )

        await self.project_repo.delete(project)
