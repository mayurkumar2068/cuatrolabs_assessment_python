"""Pydantic schemas for request/response."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


def _validate_slot(v: str) -> str:
    """Validate ISO datetime (e.g. 2025-04-20T10:00:00Z)."""
    if not v or len(v) < 10:
        raise ValueError("Invalid slot format, use ISO datetime e.g. 2025-04-20T10:00:00Z")
    s = v.replace("Z", "+00:00") if v.endswith("Z") else v
    try:
        datetime.fromisoformat(s)
    except ValueError:
        raise ValueError("Invalid datetime format")
    return v


class AssignAndBookRequest(BaseModel):
    """Assign best partner + create booking."""

    customer_id: int = Field(gt=0)
    city: str = Field(min_length=1)
    slot_start: str
    slot_end: Optional[str] = None

    _slot_start = field_validator("slot_start")(_validate_slot)
    _slot_end = field_validator("slot_end", mode="before")(lambda v: _validate_slot(v) if v else None)

    model_config = {"json_schema_extra": {"example": {"customer_id": 1, "city": "Mumbai", "slot_start": "2025-04-20T10:00:00Z"}}}


class CreateBookingRequest(BaseModel):
    """Create booking with explicit partner."""

    customer_id: int = Field(gt=0)
    partner_id: int = Field(gt=0)
    slot_start: str
    slot_end: str

    _slot_start = field_validator("slot_start")(_validate_slot)
    _slot_end = field_validator("slot_end")(_validate_slot)

    model_config = {"json_schema_extra": {"example": {"customer_id": 1, "partner_id": 1, "slot_start": "2025-04-20T10:00:00Z", "slot_end": "2025-04-20T11:00:00Z"}}}


class AssignPartnerRequest(BaseModel):
    """Assign best available partner for city + slot."""

    city: str = Field(min_length=1)
    slot_start: str
    slot_end: Optional[str] = None

    _slot_start = field_validator("slot_start")(_validate_slot)
    _slot_end = field_validator("slot_end", mode="before")(lambda v: _validate_slot(v) if v else None)

    model_config = {"json_schema_extra": {"example": {"city": "Mumbai", "slot_start": "2025-04-20T12:00:00Z"}}}


class CreatePaymentRequest(BaseModel):
    """Create payment record for booking."""

    payment_id: str
    amount: float = Field(ge=0, description="Amount in INR")

    model_config = {"json_schema_extra": {"example": {"payment_id": "pay_abc123", "amount": 500}}}


class PaymentWebhookRequest(BaseModel):
    """Webhook payload. event_id or id for idempotency."""

    event_id: Optional[str] = None
    id: Optional[str] = Field(None, description="Alias for event_id")
    payment_id: str
    status: str  # completed, pending, failed
    amount: Optional[float] = None

    model_config = {"extra": "allow", "json_schema_extra": {"example": {"event_id": "evt_1", "payment_id": "pay_abc", "status": "completed", "amount": 500}}}
