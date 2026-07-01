from typing import List, TYPE_CHECKING, Optional
import datetime
import uuid

from sqlalchemy import String, Text, ForeignKey, DateTime, func, Boolean, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.session import Base




class Place(Base):
    __tablename__ = "place"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    external_id: Mapped[str] = mapped_column(String(50), index=True)
    notes: Mapped[Optional[str]] = mapped_column(Text)
    is_visited: Mapped[bool] = mapped_column(Boolean, default=False)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    project: Mapped["Project"] = relationship(back_populates="places")
    __table_args__ = (
        UniqueConstraint("project_id", "external_id", name="uq_project_place"),
    )