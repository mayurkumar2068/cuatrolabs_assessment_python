"""Webhook API routes."""
from fastapi import APIRouter, Depends, HTTPException
from psycopg2.extensions import connection

from app.api.deps import get_db_conn
from app.schemas import PaymentWebhookRequest
from app.services import payment_service

router = APIRouter()


@router.post("/payment")
def payment_webhook(
    req: PaymentWebhookRequest,
    conn: connection = Depends(get_db_conn),
):
    """
    Idempotent payment webhook (Problem 3).
    Accepts event_id or id for idempotency.
    """
    event_id = req.event_id or req.id
    payment_id = req.payment_id
    status = req.status
    amount = req.amount

    if not event_id or not payment_id or not status:
        raise HTTPException(
            status_code=400,
            detail="Missing: event_id (or id), payment_id, status",
        )

    return payment_service.handle_payment_webhook(
        conn, event_id, payment_id, status, amount, req.model_dump()
    )
