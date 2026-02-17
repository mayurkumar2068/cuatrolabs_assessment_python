"""Database connection pool and dependency injection."""
import logging
from typing import Generator, Optional

from psycopg2 import pool
from psycopg2.extensions import connection as PgConnection

from app.core.config import settings

logger = logging.getLogger(__name__)

_db_pool: Optional[pool.ThreadedConnectionPool] = None


def get_connection_pool() -> pool.ThreadedConnectionPool:
    """Create or return existing connection pool."""
    global _db_pool
    if _db_pool is None:
        _db_pool = pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=20,
            dsn=settings.database_url,
        )
        logger.debug("Database connection pool initialized")
    return _db_pool


def close_pool() -> None:
    """Close connection pool (for shutdown)."""
    global _db_pool
    if _db_pool:
        _db_pool.closeall()
        _db_pool = None
        logger.debug("Database connection pool closed")


def get_db() -> Generator[PgConnection, None, None]:
    """
    FastAPI dependency: yields a DB connection per request.
    Connection is returned to pool in finally; uncommitted work is rolled back.
    """
    pool_instance = get_connection_pool()
    conn = pool_instance.getconn()
    try:
        yield conn
    finally:
        try:
            conn.rollback()
        except Exception:
            pass
        pool_instance.putconn(conn)
