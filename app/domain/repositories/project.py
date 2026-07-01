import datetime
from abc import ABC, abstractmethod
from typing import List, Optional
from app.infrastructure.database.models.project import Project

class ProjectRepository(ABC):
    @abstractmethod
    async def create(
        self, 
        name: str, 
        description: Optional[str], 
        start_data: Optional[datetime.datetime], 
        user_id: int
    ) -> Project:
        pass

    @abstractmethod
    async def get_by_id(self, project_id: int) -> Optional[Project]:
        pass

    @abstractmethod
    async def get_all_by_user(self, user_id: int) -> List[Project]:
        pass

    @abstractmethod
    async def update(self, project: Project) -> Project:
        pass

    @abstractmethod
    async def delete(self, project: Project) -> None:
        pass
