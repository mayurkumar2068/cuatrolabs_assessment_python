"""Booking API routes."""
from fastapi import APIRouter, Depends, HTTPException
from psycopg2.extensions import connection

from app.api.deps import get_db_conn
from app.schemas import (
    AssignAndBookRequest,
    CreateBookingRequest,
    CreatePaymentRequest,
)
from app.services import booking_service, cancellation_service, partner_service, payment_service

router = APIRouter()


@router.post("/assign-and-book", status_code=201)
def assign_and_book(
    req: AssignAndBookRequest,
    conn: connection = Depends(get_db_conn),
):
    """Assign best partner and create booking (Problems 1+2)."""
    slot_end = req.slot_end or req.slot_start
    partner_id = partner_service.assign_best_partner(conn, req.city, req.slot_start, slot_end)
    if not partner_id:
        raise HTTPException(status_code=404, detail="No available partner in this city")

    booking = booking_service.create_booking(
        conn, req.customer_id, partner_id, req.slot_start, slot_end
    )
    booking["assigned_partner_id"] = partner_id
    return booking


@router.post("", status_code=201)
def create_booking(
    req: CreateBookingRequest,
    conn: connection = Depends(get_db_conn),
):
    """Create booking with explicit partner (Problem 1)."""
    return booking_service.create_booking(
        conn, req.customer_id, req.partner_id, req.slot_start, req.slot_end
    )


@router.get("/{booking_id}")
def get_booking(
    booking_id: int,
    conn: connection = Depends(get_db_conn),
):
    """Get booking by ID."""
    booking = booking_service.get_booking_by_id(conn, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Not found")
    return booking


@router.post("/{booking_id}/cancel")
def cancel_booking(
    booking_id: int,
    conn: connection = Depends(get_db_conn),
):
    """Cancel booking with refund (Problem 4)."""
    return cancellation_service.cancel_booking(conn, booking_id)


@router.post("/{booking_id}/payments", status_code=201)
def create_payment(
    booking_id: int,
    req: CreatePaymentRequest,
    conn: connection = Depends(get_db_conn),
):
    """Create payment record for booking."""
    return payment_service.create_payment_record(
        conn, booking_id, req.payment_id, req.amount
    )
