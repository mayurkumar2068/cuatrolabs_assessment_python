"""Cancellation & refund - full/partial based on assignment and timing (Problem 4)."""
import logging
from datetime import datetime, timezone

from app.cache import CACHE_KEYS, cache
from app.core.constants import (
    AssignmentStatus,
    BookingStatus,
    ErrorCode,
    PaymentStatus,
    REFUND_PARTIAL_HOURS_THRESHOLD,
    REFUND_PARTIAL_MULTIPLIER,
    RefundType,
)
from app.core.exceptions import AlreadyCancelledError, BookingNotFoundError
from app.utils.db_helpers import row_to_dict

logger = logging.getLogger(__name__)


def cancel_booking(conn, booking_id: int):
    """
    Cancel booking with full or partial refund.
    Full refund: pending_assignment OR >= 24h before slot.
    Partial refund: assigned AND < 24h before slot.
    """
    cur = conn.cursor()
    try:
        conn.rollback()

        cur.execute(
            """
            SELECT b.*, p.id as payment_id, p.amount, p.status as payment_status
            FROM bookings b
            LEFT JOIN payments p ON p.booking_id = b.id AND p.status IN (%s, %s)
            WHERE b.id = %s
            FOR UPDATE OF b
            """,
            (PaymentStatus.COMPLETED, PaymentStatus.PENDING, booking_id),
        )
        row = cur.fetchone()
        if not row:
            conn.rollback()
            raise BookingNotFoundError(ErrorCode.BOOKING_NOT_FOUND)

        booking = row_to_dict(cur, row)
        if booking["status"] == BookingStatus.CANCELLED:
            conn.rollback()
            raise AlreadyCancelledError(ErrorCode.ALREADY_CANCELLED)

        full_amount = float(booking.get("amount") or 0)
        assignment_status = booking.get("assignment_status") or AssignmentStatus.PENDING
        slot_dt = booking["slot_start"]
        now = datetime.now(timezone.utc) if getattr(slot_dt, "tzinfo", None) else datetime.utcnow()
        hours_until = (slot_dt - now).total_seconds() / 3600

        not_yet_assigned = assignment_status == AssignmentStatus.PENDING
        eligible_full_refund = not_yet_assigned or hours_until >= REFUND_PARTIAL_HOURS_THRESHOLD
        payment_completed = booking.get("payment_status") == PaymentStatus.COMPLETED

        refund_amount = 0.0
        if payment_completed and full_amount > 0:
            refund_amount = (
                full_amount
                if eligible_full_refund
                else full_amount * REFUND_PARTIAL_MULTIPLIER
            )

        cur.execute(
            "UPDATE bookings SET status = %s, updated_at = NOW() WHERE id = %s",
            (BookingStatus.CANCELLED, booking_id),
        )

        if booking.get("payment_id") and refund_amount > 0:
            payment_status = "refunded" if refund_amount >= full_amount else "partially_refunded"
            cur.execute(
                "UPDATE payments SET status = %s, updated_at = NOW() WHERE id = %s",
                (payment_status, booking["payment_id"]),
            )
            cur.execute(
                "INSERT INTO refunds (booking_id, amount, status) VALUES (%s, %s, 'pending')",
                (booking_id, refund_amount),
            )

        conn.commit()

        slot_date = str(booking["slot_start"])[:10]
        cache.delete(CACHE_KEYS["availability"](booking["partner_id"], slot_date))
        cache.delete(CACHE_KEYS["workload"](booking["partner_id"]))

        refund_type = RefundType.FULL if eligible_full_refund else RefundType.PARTIAL
        logger.info(
            "Booking cancelled",
            extra={"booking_id": booking_id, "refund_type": refund_type, "amount": refund_amount},
        )
        return {
            "success": True,
            "refundAmount": refund_amount,
            "refundType": refund_type,
        }
    except (BookingNotFoundError, AlreadyCancelledError):
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
