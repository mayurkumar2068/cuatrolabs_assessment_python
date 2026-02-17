# Requirements vs Implementation

| Problem | Requirement | Where | Test |
|---------|-------------|-------|------|
| 1 | One per slot | UNIQUE(partner_id, slot_start) | 1.1, 1.2 |
| 1 | No double book | FOR UPDATE + unique | 1.2, concurrency |
| 1 | Atomic | rollback/commit | 1.1 |
| 1 | Invalid FK | 23503 → 400 | - |
| 2 | Available + city + workload | CTE, ORDER BY | 2.1–2.3 |
| 2 | No partner | 404 | 2.2 |
| 3 | Idempotent | gateway_event_id check | 3.2, 3.3 |
| 3 | Duplicate ok | 200, duplicate:true | 3.3 |
| 3 | Safe update | transaction, FOR UPDATE | 3.2 |
| 3 | Invalid transition | Reject | 3.4 |
| 4 | Full refund | pending_assignment or ≥24h | 4.3 |
| 4 | Partial 50% | assigned and <24h | 4.1 |
| 4 | Refund row | INSERT refunds | 4.1 |
| 4 | Already cancelled | 400 | 4.2 |
| 4 | Not found | 404 | 4.4 |
| 5 | Indexes | db/init.sql | - |
| 5 | Cache TTL | 5m avail, 2m workload | 5.1 |
| 5 | Invalidate | on book/cancel | 5.2 |

## API

| Method | Path |
|--------|------|
| POST | /api/bookings, /api/bookings/assign-and-book |
| GET | /api/bookings/{id} |
| POST | /api/bookings/{id}/payments, /api/bookings/{id}/cancel |
| POST | /api/partners/assign |
| GET | /api/partners/{id}/availability |
| POST | /api/webhooks/payment |
