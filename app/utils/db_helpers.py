"""Database result helpers - avoid repeated row-to-dict boilerplate."""
from typing import Any, Dict, List, Optional, Tuple


def row_to_dict(cursor, row: Optional[Tuple], columns: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
    """
    Convert database row to dict using cursor description.
    If columns provided, use them; else infer from cursor.description.
    """
    if row is None:
        return None
    cols = columns or [d[0] for d in cursor.description]
    return dict(zip(cols, row))


def rows_to_dicts(cursor, rows: List, columns: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """Convert list of rows to list of dicts."""
    cols = columns or [d[0] for d in cursor.description]
    return [dict(zip(cols, row)) for row in rows]
