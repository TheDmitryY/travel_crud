import datetime
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.domain.repositories.project import ProjectRepository
from app.infrastructure.database.models.project import Project

class SQLProjectRepository(ProjectRepository):
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self, 
        name: str, 
        description: Optional[str], 
        start_data: Optional[datetime.datetime], 
        user_id: int
    ) -> Project:
        project = Project(
            name=name,
            description=description,
            start_data=start_data,
            user_id=user_id
        )
        self.db.add(project)
        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def get_by_id(self, project_id: int) -> Optional[Project]:
        result = await self.db.execute(
            select(Project)
            .where(Project.id == project_id)
            .options(selectinload(Project.places))
        )
        return result.scalar_one_or_none()

    async def get_all_by_user(self, user_id: int) -> List[Project]:
        result = await self.db.execute(
            select(Project)
            .where(Project.user_id == user_id)
            .options(selectinload(Project.places))
        )
        return list(result.scalars().all())

    async def update(self, project: Project) -> Project:
        await self.db.commit()
        await self.db.refresh(project)
        return project

    async def delete(self, project: Project) -> None:
        await self.db.delete(project)
        await self.db.commit()
