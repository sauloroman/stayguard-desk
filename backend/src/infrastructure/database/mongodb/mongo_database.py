"""MongoDB Atlas connection manager mirroring BiblioCloud's MongoDatabase."""

from __future__ import annotations

import certifi
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.domain.errors.domain_errors import InfrastructureDomainError


class MongoDatabase:
    """Singleton connection lifecycle for MongoDB Atlas."""

    _client: AsyncIOMotorClient | None = None
    _database: AsyncIOMotorDatabase | None = None
    _db_name: str = ""

    @classmethod
    async def connect(cls, mongo_uri: str, db_name: str) -> AsyncIOMotorDatabase:
        if not mongo_uri.strip():
            raise InfrastructureDomainError(
                "MONGODB_URI is required to connect to MongoDB Atlas."
            )

        cls._client = AsyncIOMotorClient(
            mongo_uri,
            tlsCAFile=certifi.where(),
            serverSelectionTimeoutMS=8000,
        )
        cls._database = cls._client[db_name]
        cls._db_name = db_name

        try:
            await cls._database.command("ping")
        except Exception as exc:
            cls.disconnect()
            raise InfrastructureDomainError(
                f"Failed to connect to MongoDB Atlas database '{db_name}': {exc}"
            ) from exc

        print(f'MongoDB connected to database "{db_name}"')
        return cls._database

    @classmethod
    def get_database(cls) -> AsyncIOMotorDatabase:
        if cls._database is None:
            raise InfrastructureDomainError(
                "MongoDB is not connected. Call MongoDatabase.connect() first."
            )
        return cls._database

    @classmethod
    def is_connected(cls) -> bool:
        return cls._database is not None

    @classmethod
    def disconnect(cls) -> None:
        if cls._client is not None:
            cls._client.close()
        cls._client = None
        cls._database = None
        cls._db_name = ""
