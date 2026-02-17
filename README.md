# Cuatro Labs - Slot Booking API

FastAPI + PostgreSQL. Senior Backend assessment.

## Setup

```bash
# 1. Virtual env
python3 -m venv venv
source venv/bin/activate   # Mac/Linux
# Windows: venv\Scripts\activate

# 2. Install
pip install -r requirements.txt

# 3. DB
createdb cuatrolabs_booking
cp .env.example .env
python scripts/init_db.py
python scripts/seed_db.py
```

## Run

```bash
uvicorn app.main:app --reload --port 3000
```

**Docker:**
```bash
docker compose up -d
# API on :3000, DB auto-init with seed data
```

## Docs

- Swagger: http://localhost:3000/docs
- ReDoc: http://localhost:3000/redoc

## Tests

```bash
python scripts/seed_db.py
python tests/test_comprehensive.py
python tests/test_concurrency.py
```

Python 3.9+, PostgreSQL 14+.
