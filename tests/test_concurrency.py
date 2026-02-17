#!/usr/bin/env python3
"""Problem 1 - Concurrency: 10 simultaneous requests, only 1 must succeed."""
import json
import threading
from datetime import datetime, timedelta
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = "http://localhost:3000"
future = datetime.utcnow() + timedelta(days=60)
slot = future.strftime("%Y-%m-%d") + "T20:00:00Z"
slot_end = future.strftime("%Y-%m-%d") + "T21:00:00Z"

results = []


def create_booking():
    try:
        req = Request(
            f"{BASE}/api/bookings",
            data=json.dumps({
                "customer_id": 1, "partner_id": 1,
                "slot_start": slot, "slot_end": slot_end,
            }).encode(),
            method="POST",
        )
        req.add_header("Content-Type", "application/json")
        with urlopen(req, timeout=10) as r:
            results.append(("success", r.getcode(), json.loads(r.read().decode())))
    except HTTPError as e:
        body = json.loads(e.read().decode()) if e.fp else {}
        results.append(("rejected", e.code, body))


if __name__ == "__main__":
    threads = [threading.Thread(target=create_booking) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    success = [r for r in results if r[0] == "success" and r[1] == 201]
    rejected = [r for r in results if r[1] == 409 or "SLOT" in str(r[2]).upper()]

    print("Concurrency Test: 10 simultaneous requests for same partner+slot")
    print(f"Success (201): {len(success)}")
    print(f"Rejected (409): {len(rejected)}")

    if len(success) == 1 and len(rejected) >= 8:
        print("\n✓ PASS: Concurrency safe")
        exit(0)
    else:
        print("\n✗ FAIL")
        exit(1)
