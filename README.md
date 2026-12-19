# Kisan Setu
Government-benefits discovery and application assistance for farmers and families in India. Punjab first.

## Backend (Step 1: Foundation)
cd backend && pip install -r requirements.txt
alembic upgrade head        # create or update the database tables
pytest                      # run tests
uvicorn app.main:app --reload   # http://localhost:8000/docs
Set DATABASE_URL=postgresql+psycopg://user:pass@host/db for PostgreSQL (SQLite by default for local dev).

## Rules of the project
- Only schemes with status "verified" are ever shown or matched.
- Eligibility is transparent rules (app/engine.py), never an AI guess.
- No Aadhaar, bank details or OTPs are collected.

## Run everything with Docker
1. Create a file named `.env` in the main folder with one line: `POSTGRES_PASSWORD=choose-a-password`
   (never commit this file; Git ignores it)
2. Run `docker compose up --build`
3. Open http://localhost:8000/docs
