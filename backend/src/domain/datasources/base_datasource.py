"""Generic base datasource contract mirroring BiblioCloud base.datasource.ts."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Generic, TypeVar

from src.domain.interfaces.query_options import PaginatedResult, QueryOptions

T = TypeVar("T")


class BaseDatasource(ABC, Generic[T]):
    """Abstract CRUD + dynamic query datasource contract."""

    @abstractmethod
    async def create(self, entity: T) -> T:
        raise NotImplementedError

    @abstractmethod
    async def find_many(
        self, options: QueryOptions | None = None
    ) -> PaginatedResult[dict[str, Any]]:
        raise NotImplementedError

    @abstractmethod
    async def find_by_id(self, entity_id: str) -> T | None:
        raise NotImplementedError

    @abstractmethod
    async def update_by_id(
        self, entity_id: str, updates: dict[str, Any]
    ) -> T | None:
        raise NotImplementedError

    @abstractmethod
    async def delete_by_id(self, entity_id: str) -> bool:
        raise NotImplementedError
