"""Partner API routes."""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from psycopg2.extensions import connection

from app.api.deps import get_db_conn
from app.schemas import AssignPartnerRequest
from app.services import availability_service, partner_service

router = APIRouter()


@router.post("/assign")
def assign_partner(
    req: AssignPartnerRequest,
    conn: connection = Depends(get_db_conn),
):
    """Get best available partner for city and slot (Problem 2)."""
    slot_end = req.slot_end or req.slot_start
    partner_id = partner_service.assign_best_partner(conn, req.city, req.slot_start, slot_end)
    if not partner_id:
        raise HTTPException(status_code=404, detail="No available partner found")
    return {"partner_id": partner_id}


@router.get("/{partner_id}/availability")
def get_availability(
    partner_id: int,
    date: Optional[str] = Query(None),
    conn: connection = Depends(get_db_conn),
):
    """Get available slots for partner on date (Problem 5 - cached)."""
    date_str = date or datetime.utcnow().strftime("%Y-%m-%d")
    slots = availability_service.get_available_slots(conn, partner_id, date_str)
    return {"slots": slots}
