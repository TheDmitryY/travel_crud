from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.domain.repositories.place import PlaceRepository
from app.infrastructure.database.models.place import Place

class SQLPlaceRepository(PlaceRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self, 
        project_id: int, 
        external_id: str, 
        notes: Optional[str], 
        is_visited: bool
    ) -> Place:
        place = Place(
            project_id=project_id,
            external_id=external_id,
            notes=notes,
            is_visited=is_visited
        )
        self.db.add(place)
        await self.db.commit()
        await self.db.refresh(place)
        return place

    async def get_by_id(self, place_id: int) -> Optional[Place]:
        result = await self.db.execute(
            select(Place).where(Place.id == place_id)
        )
        return result.scalar_one_or_none()

    async def get_by_project_and_external_id(self, project_id: int, external_id: str) -> Optional[Place]:
        result = await self.db.execute(
            select(Place)
            .where(Place.project_id == project_id)
            .where(Place.external_id == external_id)
        )
        return result.scalar_one_or_none()

    async def get_all_by_project(self, project_id: int) -> List[Place]:
        result = await self.db.execute(
            select(Place).where(Place.project_id == project_id)
        )
        return list(result.scalars().all())

    async def update(self, place: Place) -> Place:
        await self.db.commit()
        await self.db.refresh(place)
        return place

    async def delete(self, place: Place) -> None:
        await self.db.delete(place)
        await self.db.commit()
