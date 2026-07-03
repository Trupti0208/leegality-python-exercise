from fastapi import Request, status
from fastapi.responses import JSONResponse

from app.core.logging import logger
from app.exceptions.exceptions import AppException


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    logger.error(f"Application error: {exc.message}")

    response_data = {"error": exc.message}
    if exc.details:
        response_data.update(exc.details)

    return JSONResponse(status_code=exc.status_code, content=response_data)


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"error": "Internal server error"},
    )
