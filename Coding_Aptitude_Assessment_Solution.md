# Cuatro Labs - Backend Assessment (Python/FastAPI)

Python 3.9+, FastAPI. Slot booking API for the Senior Backend engineer test.

## What’s Implemented

**P1 – Slot Booking (30)**  
`booking_service.py` – one booking per partner/slot, `UNIQUE` constraint + `SELECT FOR UPDATE` for double-booking, atomic transactions, concurrency-safe.

**P2 – Partner Assignment (20)**  
`partner_service.py` – `NOT EXISTS` for availability, same city, lowest workload CTE, tie-break by `partner_id`.

**P3 – Payment Webhook (25)**  
`payment_service.py` – idempotent via `gateway_event_id`, duplicate events return 200 with `duplicate: true`, single transaction for payment + booking update, valid transitions only.

**P4 – Cancellation & Refund (15)**  
`cancellation_service.py` – full refund if pending_assignment or ≥24h before slot; partial (50%) if assigned and <24h; refund row in `refunds`; 400 if already cancelled.

**P5 – Performance (10)**  
`db/init.sql` – partial indexes; `cache.py` – TTL 5min availability, 2min workload; cache invalidated on book/cancel.

## Structure

```
app/
├── core/       config, constants, exceptions
├── api/routes/ bookings, partners, webhooks
├── services/   booking, partner, payment, cancellation, availability
└── utils/      db_helpers
```

## Run

```bash
pip install -r requirements.txt
python scripts/init_db.py
python scripts/seed_db.py
uvicorn app.main:app --port 3000
```

## Tests

```bash
python scripts/seed_db.py
python tests/test_comprehensive.py
python tests/test_concurrency.py
```

Swagger: http://localhost:3000/docs  
See `REQUIREMENTS_COVERAGE.md` for requirement → file/test mapping.
