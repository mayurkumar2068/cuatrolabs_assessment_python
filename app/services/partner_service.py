"""Partner assignment - availability, workload, city (Problem 2)."""
from typing import Optional

from app.core.constants import BookingStatus


def assign_best_partner(
    conn, city: str, slot_start: str, slot_end: Optional[str] = None
) -> Optional[int]:
    """
    Return best partner_id: available in slot, same city, lowest workload, tie-break by id.
    """
    cur = conn.cursor()
    try:
        cur.execute(
            """
            WITH partner_workload AS (
                SELECT partner_id, COUNT(*) as active_count
                FROM bookings
                WHERE status IN (%s, %s) AND slot_start >= NOW()
                GROUP BY partner_id
            ),
            available_partners AS (
                SELECT p.id as partner_id, COALESCE(w.active_count, 0) as workload
                FROM partners p
                LEFT JOIN partner_workload w ON p.id = w.partner_id
                WHERE p.city = %s AND p.is_active = true
                  AND NOT EXISTS (
                    SELECT 1 FROM bookings b
                    WHERE b.partner_id = p.id AND b.slot_start = %s AND b.status != 'cancelled'
                  )
            )
            SELECT partner_id FROM available_partners
            ORDER BY workload ASC, partner_id ASC
            LIMIT 1
            """,
            (BookingStatus.CONFIRMED, BookingStatus.PENDING_PAYMENT, city, slot_start),
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        cur.close()
