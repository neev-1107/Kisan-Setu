"""Every error has the same shape, and users never see internal details."""
import logging
import uuid

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

log = logging.getLogger("kisan")


def error(request: Request, status: int, message: str):
    return JSONResponse({"error": {"message": message, "request_id": request.state.request_id}}, status_code=status)


def setup_errors(app: FastAPI):
    @app.middleware("http")
    async def add_request_id(request: Request, call_next):
        request.state.request_id = uuid.uuid4().hex  # helps find one request in the logs
        try:
            response = await call_next(request)
        except Exception:
            log.exception("request_id=%s crashed", request.state.request_id)
            response = error(request, 500, "Something went wrong")
        response.headers["X-Request-ID"] = request.state.request_id
        log.info("request_id=%s %s %s %s", request.state.request_id, request.method,
                 request.url.path, response.status_code)
        return response

    @app.exception_handler(HTTPException)
    async def http_error(request: Request, exc: HTTPException):
        return error(request, exc.status_code, str(exc.detail))

    @app.exception_handler(RequestValidationError)
    async def bad_input(request: Request, exc: RequestValidationError):
        return error(request, 422, "Invalid input")
