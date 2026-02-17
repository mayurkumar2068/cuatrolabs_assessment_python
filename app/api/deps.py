"""FastAPI dependencies."""
from typing import Generator

from psycopg2.extensions import connection as PgConnection

from app.database import get_db


def get_db_conn() -> Generator[PgConnection, None, None]:
    """Dependency alias for database connection."""
    yield from get_db()
