from abc import ABC, abstractmethod
from typing import List, Optional
from app.infrastructure.database.models.place import Place

class PlaceRepository(ABC):
    @abstractmethod
    async def create(
        self, 
        project_id: int, 
        external_id: str, 
        notes: Optional[str], 
        is_visited: bool
    ) -> Place:
        pass

    @abstractmethod
    async def get_by_id(self, place_id: int) -> Optional[Place]:
        pass

    @abstractmethod
    async def get_by_project_and_external_id(self, project_id: int, external_id: str) -> Optional[Place]:
        pass

    @abstractmethod
    async def get_all_by_project(self, project_id: int) -> List[Place]:
        pass

    @abstractmethod
    async def update(self, place: Place) -> Place:
        pass

    @abstractmethod
    async def delete(self, place: Place) -> None:
        pass
