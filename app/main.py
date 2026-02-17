"""FastAPI application entrypoint and global configuration."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.routes.health import router as health_router
from app.routes.upload import router as upload_router
from app.routes.reports import router as reports_router
from app.utils.logging import setup_logging, get_logger
from app.database.mongo import init_mongo, close_mongo


setup_logging()
logger = get_logger(__name__)

app = FastAPI(title="DataSherlock", version="1.0.0")

app.include_router(health_router)
app.include_router(upload_router)
app.include_router(reports_router)


@app.on_event("startup")
async def startup_event():
    await init_mongo()
    logger.info("MongoDB initialized")


@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo()
    logger.info("MongoDB connection closed")


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    logger.warning("HTTP error", extra={"status_code": exc.status_code, "detail": exc.detail})
    return JSONResponse(status_code=exc.status_code, content={"success": False, "error": exc.detail})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.warning("Validation error", extra={"errors": exc.errors()})
    return JSONResponse(status_code=422, content={"success": False, "error": "Validation error", "details": exc.errors()})


@app.get("/")
async def root():
    return {"success": True, "message": "DataSherlock API"}
