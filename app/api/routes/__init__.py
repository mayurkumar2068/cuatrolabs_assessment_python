"""API route modules."""
from fastapi import APIRouter

from app.api.routes import bookings, partners, webhooks

api_router = APIRouter(prefix="/api")

api_router.include_router(bookings.router, prefix="/bookings", tags=["bookings"])
api_router.include_router(partners.router, prefix="/partners", tags=["partners"])
api_router.include_router(webhooks.router, prefix="/webhooks", tags=["webhooks"])
