# FinSight Backend Testing

FinSight's backend test suite uses pytest, FastAPI TestClient, pytest-cov, and boundary fakes for Supabase, Gemini, Redis, OCR, and vector services.

## Run locally

```bash
cd backend
python -m pip install -r requirements-dev.txt
python -m pytest -q
python -m pytest --cov=app --cov-report=term-missing --cov-report=html:coverage-html -q
```

Open `backend/coverage-html/index.html` for the HTML report. The coverage configuration excludes test modules and generated cache files from the application denominator.

## Test groups

```bash
python -m pytest -m unit -q
python -m pytest -m api -q
python -m pytest -m integration -q
python -m pytest -m security -q
```

Unit tests cover merchant normalization, categorization, goals, safety, and deterministic evaluation. API tests cover the public health check, protected transaction, ingestion, agent, goal, and evaluation routes. Integration-boundary tests verify transaction fingerprinting and Supabase query construction without connecting to a database.

## External services

Ordinary tests never call Gemini, Redis, or a production Supabase project. The test suite overrides authentication and replaces external clients at their boundaries. This verifies application-level user-id filtering and route protection; it does not independently prove PostgreSQL Row-Level Security.

For optional RLS verification, create a separate Supabase test project, apply the schema migration, create two disposable test users, insert data for each user, and run authenticated queries using each user's anon token. Never use service-role credentials or production financial data in that procedure.

## Known coverage gaps

The remaining lower-coverage areas are the Gemini-backed language paths, PDF/OCR extraction, Celery receipt jobs, and full Supabase execution. These require deterministic fixture corpora or dedicated disposable infrastructure and should be added before claiming production-level extraction reliability.
