"""
Cuatro Labs - Slot Booking API
FastAPI application with structured routing and exception handling.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import api_router
from app.core.exceptions import AppException
from app.core.logging_config import setup_logging
from app.database import close_pool

# Configure logging before other imports that may log
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup/shutdown."""
    yield
    close_pool()


app = FastAPI(
    title="Cuatro Labs - Slot Booking API",
    description="Slot-based booking system - Backend/Full-Stack Engineer assessment",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "bookings", "description": "Create, get, cancel bookings; create payments"},
        {"name": "partners", "description": "Assign partner, get availability"},
        {"name": "webhooks", "description": "Payment webhook (idempotent)"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(AppException)
def app_exception_handler(request, exc: AppException):
    """Convert custom exceptions to HTTP responses."""
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.exception_handler(Exception)
def catchall_handler(request, exc: Exception):
    """DB/parse errors -> 400; else 500."""
    import logging
    logging.getLogger(__name__).exception("Unhandled: %s", exc)
    err_str = str(exc).lower()
    if "invalid input" in err_str or "23502" in err_str or "23503" in err_str:
        return JSONResponse(status_code=400, content={"detail": "Invalid request data"})
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


app.include_router(api_router)
