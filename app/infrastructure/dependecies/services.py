from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.database.session import get_db
from app.infrastructure.database.repositories.project import SQLProjectRepository
from app.infrastructure.database.repositories.place import SQLPlaceRepository
from app.domain.services.project_service import ProjectService
from app.domain.services.place_service import PlaceService
from app.domain.repositories.project import ProjectRepository
from app.domain.repositories.place import PlaceRepository

def get_project_repository(db: AsyncSession = Depends(get_db)) -> ProjectRepository:
    return SQLProjectRepository(db)

def get_place_repository(db: AsyncSession = Depends(get_db)) -> PlaceRepository:
    return SQLPlaceRepository(db)

def get_project_service(
    project_repo: ProjectRepository = Depends(get_project_repository),
    place_repo: PlaceRepository = Depends(get_place_repository)
) -> ProjectService:
    return ProjectService(project_repo, place_repo)

def get_place_service(
    place_repo: PlaceRepository = Depends(get_place_repository),
    project_repo: ProjectRepository = Depends(get_project_repository)
) -> PlaceService:
    return PlaceService(place_repo, project_repo)
