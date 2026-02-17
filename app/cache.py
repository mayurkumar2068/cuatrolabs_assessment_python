"""In-memory cache with TTL (Problem 5)."""
from datetime import datetime, timedelta
from typing import Any, Dict, Tuple


class InMemoryCache:
    """Simple TTL cache."""

    def __init__(self, default_ttl_seconds: int = 300):
        self._store: Dict[str, Tuple[Any, datetime]] = {}
        self._default_ttl = timedelta(seconds=default_ttl_seconds)

    def get(self, key: str):
        item = self._store.get(key)
        if not item:
            return None
        value, expires = item
        if datetime.utcnow() > expires:
            del self._store[key]
            return None
        return value

    def set(self, key: str, value: Any, ttl_seconds=None) -> None:
        ttl = ttl_seconds or self._default_ttl.total_seconds()
        expires = datetime.utcnow() + timedelta(seconds=ttl)
        self._store[key] = (value, expires)

    def delete(self, key: str) -> None:
        self._store.pop(key, None)


cache = InMemoryCache(300)

CACHE_KEYS = {
    "availability": lambda partner_id, date: f"avail:{partner_id}:{date}",
    "workload": lambda partner_id: f"workload:{partner_id}",
}

CACHE_TTL = {"availability": 300, "workload": 120}
