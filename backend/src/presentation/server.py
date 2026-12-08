"""FastAPI server factory and runner mirroring BiblioCloud's Server."""

from __future__ import annotations

from contextlib import asynccontextmanager

import uvicorn
from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.config.envs import envs
from src.infrastructure.database.mongodb.mongo_database import MongoDatabase
from src.presentation.dependencies import container
from src.presentation.middlewares.error_handler import register_error_handlers


def create_fastapi_app(routes: APIRouter) -> FastAPI:
    """Create and configure the FastAPI application instance."""

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        mongo_uri = envs.require_mongo_uri()
        await MongoDatabase.connect(mongo_uri=mongo_uri, db_name=envs.MONGO_DB_NAME)
        container.xgboost_datasource.load_artifacts()
        print("XGBoost & Baseline ML artifacts loaded successfully")
        try:
            yield
        finally:
            MongoDatabase.disconnect()

    app = FastAPI(
        title="StayGuard AI API",
        description="Backend en Python (Clean Architecture + XGBoost + MongoDB Atlas)",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=envs.cors_origins_list or ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(routes)
    register_error_handlers(app)

    return app


class Server:
    """Server runner matching BiblioCloud's Server class."""

    def __init__(self, port: int, routes: APIRouter) -> None:
        self.port = port
        self.app = create_fastapi_app(routes)

    def start(self) -> None:
        print(f"Server running on port {self.port}")
        uvicorn.run(self.app, host="0.0.0.0", port=self.port)
