"""Payment webhook - idempotent, duplicate handling (Problem 3)."""
import json
import logging
from typing import Any, Optional

from app.core.constants import (
    PAYMENT_TRANSITIONS,
    PaymentStatus,
)
from app.core.exceptions import BookingNotFoundError

logger = logging.getLogger(__name__)


def create_payment_record(
    conn, booking_id: int, payment_id: str, amount: float
):
    """Create payment record for booking."""
    cur = conn.cursor()
    try:
        cur.execute(
            "SELECT id FROM bookings WHERE id = %s AND status != 'cancelled'",
            (booking_id,),
        )
        if not cur.fetchone():
            raise BookingNotFoundError("Booking not found or already cancelled")

        cur.execute(
            """
            INSERT INTO payments (booking_id, payment_id, amount, status)
            VALUES (%s, %s, %s, %s)
            RETURNING id, booking_id, payment_id, amount, currency, status, created_at, updated_at
            """,
            (booking_id, payment_id, amount, PaymentStatus.PENDING),
        )
        row = cur.fetchone()
        conn.commit()
        cols = [d[0] for d in cur.description]
        return dict(zip(cols, row))
    except BookingNotFoundError:
        raise
    finally:
        cur.close()


def handle_payment_webhook(
    conn,
    event_id: str,
    payment_id: str,
    status: str,
    amount: Optional[float] = None,
    metadata: Optional[dict] = None,
):
    """Idempotent webhook handler - handles duplicates via gateway_event_id."""
    cur = conn.cursor()
    try:
        conn.rollback()

        cur.execute("SELECT id FROM payments WHERE gateway_event_id = %s", (event_id,))
        if cur.fetchone():
            conn.rollback()
            return {"success": True, "message": "Already processed (idempotent)", "duplicate": True}

        cur.execute("SELECT * FROM payments WHERE payment_id = %s FOR UPDATE", (payment_id,))
        row = cur.fetchone()
        if not row:
            conn.rollback()
            return {"success": False, "error": "Payment record not found"}

        cols = [d[0] for d in cur.description]
        payment = dict(zip(cols, row))
        current_status = payment["status"]
        allowed = PAYMENT_TRANSITIONS.get(current_status, [])

        if status not in allowed:
            conn.rollback()
            return {
                "success": False,
                "error": f"Invalid transition: {current_status} -> {status}",
            }

        cur.execute(
            """
            UPDATE payments SET status = %s, gateway_event_id = %s, gateway_response = %s, updated_at = NOW()
            WHERE id = %s
            """,
            (status, event_id, json.dumps(metadata or {}), payment["id"]),
        )

        if status == PaymentStatus.COMPLETED:
            cur.execute(
                """
                UPDATE bookings SET status = 'confirmed', assignment_status = 'assigned', updated_at = NOW()
                WHERE id = %s
                """,
                (payment["booking_id"],),
            )

        conn.commit()
        logger.info("Payment webhook processed", extra={"payment_id": payment_id, "status": status})
        return {"success": True, "message": "Payment and booking updated"}
    except Exception as e:
        conn.rollback()
        if getattr(e, "pgcode", None) == "23505":
            return {"success": True, "message": "Duplicate event ignored (idempotent)", "duplicate": True}
        raise
    finally:
        cur.close()
