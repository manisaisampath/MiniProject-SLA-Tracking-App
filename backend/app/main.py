from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.api.errors import (
    http_error_handler,
    unexpected_error_handler,
    validation_error_handler,
)
from app.core.config import frontend_origin
from app.db.connection import database_path as resolve_database_path
from app.db.connection import initialize_database


def create_app(database_path: str | Path | None = None) -> FastAPI:
    resolved_database_path = resolve_database_path(database_path)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        initialize_database(app.state.database_path)
        yield

    app = FastAPI(
        title="SLA Task Tracking API",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.state.database_path = resolved_database_path
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[frontend_origin()],
        allow_credentials=False,
        allow_methods=["GET", "POST", "PATCH"],
        allow_headers=["Content-Type"],
    )
    app.add_exception_handler(RequestValidationError, validation_error_handler)
    app.add_exception_handler(HTTPException, http_error_handler)
    app.add_exception_handler(Exception, unexpected_error_handler)

    from app.api.routes.dashboard import router as dashboard_router
    from app.api.routes.tasks import router as tasks_router

    app.include_router(tasks_router, prefix="/api")
    app.include_router(dashboard_router, prefix="/api")
    return app


app = create_app()
