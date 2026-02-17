"""Problem 5: Cached availability - TTL + invalidation."""

from app.cache import CACHE_KEYS, CACHE_TTL, cache
from app.utils.db_helpers import rows_to_dicts


def get_available_slots(conn, partner_id: int, date: str):
    """Get available slots for partner on date (cached)."""
    key = CACHE_KEYS["availability"](partner_id, date)
    cached = cache.get(key)
    if cached is not None:
        return cached

    cur = conn.cursor()
    cur.execute(
        """
        SELECT slot_start, slot_end
        FROM (
            SELECT
                (date_trunc('day', %s::date) + (n || ' hours')::interval)::timestamp as slot_start,
                (date_trunc('day', %s::date) + ((n+1) || ' hours')::interval)::timestamp as slot_end
            FROM generate_series(9, 17) n
        ) slots
        WHERE NOT EXISTS (
            SELECT 1 FROM bookings b
            WHERE b.partner_id = %s AND b.slot_start = slots.slot_start AND b.status NOT IN ('cancelled')
        )
        ORDER BY slot_start
        """,
        (date, date, partner_id),
    )
    slots = rows_to_dicts(cur, cur.fetchall())
    cache.set(key, slots, CACHE_TTL["availability"])
    return slots
