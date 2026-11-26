# FinSight Enhancement Implementation

This document records the implementation of the product and development plans.

## Completed

### Evaluation foundation

- `backend/app/evaluation/questions.json` contains the repeatable baseline question set.
- `backend/app/services/evaluation.py` runs cases, records latency, evidence count, numerical error, and local quality scores in `backend/data/evaluation_runs.json`.
- `backend/run_evaluation.py` runs the suite from a terminal and writes a JSON experiment result.
- Numerical questions are checked against programmatic metrics before an answer is returned.
- External LLM judging is intentionally disabled by default so transaction context is not sent to a third party without explicit opt-in.

### Deterministic financial reasoning

- Exact arithmetic questions use the complete structured transaction set.
- Semantic retrieval remains available for contextual questions.
- Biggest-expense questions are debit-only.
- Currency conversion is applied before totals and comparisons.
- Agent responses are passed through a safety layer that rejects unsupported financial actions and inconsistent numeric claims.

### Financial goals

- Goals support target amount, current amount, date range, status, notes, currency, and manual or automatic tracking.
- Goal progress calculates percentage complete, expected amount, variance, remaining amount, deadline status, and required monthly contribution.
- Goal planning identifies the largest discretionary categories and produces deterministic recommendations.
- Goal progress is recalculated after PDF confirmation and receipt processing when `tracking_mode` is `auto`.
- The React frontend includes a Goals screen for creation, progress review, and deletion.

### Data integrity and retrieval

- Transaction fingerprints support idempotent Supabase upserts.
- Embedding creation uses one canonical Gemini embedding path rather than mixing 384-dimensional and 768-dimensional vectors.
- Docker Compose passes backend and frontend Supabase configuration.

## API additions

- `GET /api/goals`
- `POST /api/goals`
- `PATCH /api/goals/{goal_id}`
- `GET /api/goals/{goal_id}/progress`
- `GET /api/goals/{goal_id}/plan`
- `POST /api/goals/recalculate`
- `DELETE /api/goals/{goal_id}`
- `POST /api/evaluation/run`

## Database action

Run [supabase_schema_goals.sql](supabase_schema_goals.sql) in the Supabase SQL editor. It creates the goals table, row-level security, tracking mode, and transaction fingerprint uniqueness.

## Verification

The following checks are available without external model calls:

```bash
cd backend
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest app/test_goals.py app/test_evaluation.py -q
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python run_evaluation.py --user-id YOUR_USER_ID
```

The current managed environment does not have `pytest` installed and blocks bytecode writes, so source AST checks and direct deterministic assertions are used until dependencies are installed locally.

## Remaining production hardening

- Rotate all credentials currently stored in the local environment file before deployment.
- Run the Supabase schema migration and verify the `match_transactions` function uses the same embedding column and dimension as the application.
- Install Python 3.11 or 3.12 for the supported Gemini/protobuf stack.
- Add a consent-gated external LLM judge only if the user explicitly accepts sending evaluation context to Gemini.
- Add CI to run backend tests, frontend build, migration checks, and a seeded end-to-end smoke test.
