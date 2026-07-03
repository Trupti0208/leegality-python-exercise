from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.database import Base, engine
from app.core.logging import logger
from app.exceptions.exceptions import AppException
from app.exceptions.handler import (app_exception_handler,
                                    generic_exception_handler)
from app.middlewares.logging import LoggingMiddleware
from app.routers import edges, nodes, routes


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    logger.error(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"error": "Validation error", "details": exc.errors()},
    )


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Network Route Optimization API",
    description="REST API for optimizing network routes using Dijkstra's algorithm",
    version="1.0.0",
)

app.add_middleware(LoggingMiddleware)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(nodes.router)
app.include_router(edges.router)
app.include_router(routes.router)


@app.get("/")
def root() -> dict:
    """Root endpoint providing API information."""
    return {
        "message": "Network Route Optimization API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health_check() -> dict:
    """Health check endpoint."""
    return {"status": "healthy"}
