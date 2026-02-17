"""Slot-based booking - atomic, concurrency-safe (Problem 1)."""
import logging
from typing import Any

import psycopg2

from app.cache import CACHE_KEYS, cache
from app.core.constants import (
    AssignmentStatus,
    BookingStatus,
    ErrorCode,
)
from app.core.exceptions import SlotAlreadyBookedError
from app.utils.db_helpers import row_to_dict

logger = logging.getLogger(__name__)

BOOKING_COLUMNS = [
    "id", "partner_id", "customer_id", "slot_start", "slot_end",
    "status", "assignment_status", "created_at", "updated_at",
]


def create_booking(
    conn, customer_id: int, partner_id: int, slot_start: str, slot_end: str
):
    """
    Create booking with double-booking prevention.
    Uses FOR UPDATE for concurrency safety.
    """
    cur = conn.cursor()
    try:
        conn.rollback()

        cur.execute(
            """
            SELECT id FROM bookings
            WHERE partner_id = %s AND slot_start = %s AND status != %s
            FOR UPDATE
            """,
            (partner_id, slot_start, BookingStatus.CANCELLED),
        )
        if cur.fetchone():
            conn.rollback()
            raise SlotAlreadyBookedError(ErrorCode.SLOT_ALREADY_BOOKED)

        cur.execute(
            """
            INSERT INTO bookings (partner_id, customer_id, slot_start, slot_end, status, assignment_status)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, partner_id, customer_id, slot_start, slot_end, status, assignment_status, created_at, updated_at
            """,
            (partner_id, customer_id, slot_start, slot_end, BookingStatus.PENDING_PAYMENT, AssignmentStatus.PENDING),
        )
        row = cur.fetchone()
        conn.commit()

        slot_date = slot_start[:10] if slot_start else ""
        cache.delete(CACHE_KEYS["availability"](partner_id, slot_date))
        cache.delete(CACHE_KEYS["workload"](partner_id))

        booking = row_to_dict(cur, row, BOOKING_COLUMNS)
        logger.info("Booking created", extra={"booking_id": booking["id"], "partner_id": partner_id})
        return booking

    except psycopg2.IntegrityError as e:
        conn.rollback()
        if e.pgcode == "23505":
            raise SlotAlreadyBookedError(ErrorCode.SLOT_ALREADY_BOOKED)
        if e.pgcode == "23503":
            from app.core.exceptions import InvalidRequestError
            raise InvalidRequestError(ErrorCode.INVALID_PARTNER_OR_CUSTOMER)
        raise
    except SlotAlreadyBookedError:
        raise
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()


def get_booking_by_id(conn, booking_id: int):
    """Get booking with partner and customer names."""
    cur = conn.cursor()
    try:
        cur.execute(
            """
            SELECT b.*, p.name as partner_name, c.name as customer_name
            FROM bookings b
            JOIN partners p ON p.id = b.partner_id
            JOIN customers c ON c.id = b.customer_id
            WHERE b.id = %s
            """,
            (booking_id,),
        )
        row = cur.fetchone()
        return row_to_dict(cur, row)
    finally:
        cur.close()
