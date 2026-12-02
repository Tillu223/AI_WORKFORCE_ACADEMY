"""Base repository for common CRUD operations."""

from typing import Generic, TypeVar, Optional, List
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import Base

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """Generic repository for CRUD operations."""

    def __init__(self, session: AsyncSession, model: type[T]):
        """Initialize repository with session and model."""
        self.session = session
        self.model = model

    async def create(self, obj_in: dict) -> T:
        """Create new record."""
        db_obj = self.model(**obj_in)
        self.session.add(db_obj)
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def get(self, id: int) -> Optional[T]:
        """Get record by ID."""
        result = await self.session.execute(select(self.model).where(self.model.id == id))
        return result.scalars().first()

    async def get_by_id(self, id: int) -> Optional[T]:
        """Get record by ID (alias for get)."""
        return await self.get(id)

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        """Get all records with pagination."""
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def update(self, obj_or_id, obj_in: dict = None) -> Optional[T]:
        """Update record. Can be called as update(id, dict) or update(obj)."""
        if isinstance(obj_or_id, int):
            db_obj = await self.get(obj_or_id)
            if not db_obj or obj_in is None:
                return None
            for field, value in obj_in.items():
                setattr(db_obj, field, value)
        else:
            db_obj = obj_or_id
        await self.session.commit()
        await self.session.refresh(db_obj)
        return db_obj

    async def delete(self, id: int) -> bool:
        """Delete record."""
        db_obj = await self.get(id)
        if not db_obj:
            return False
        await self.session.delete(db_obj)
        await self.session.commit()
        return True
