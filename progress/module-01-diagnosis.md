# Module 01 Diagnosis Notes

## Bug 1: Service Will Not Start
- Symptom: `Database Error: DATABASE_URL environment variable is missing!`
- Hypothesis A: Missing `DATABASE_URL` key in `.env`.
  - Command: `cat .env`
  - Observation: Found `DB_URL` instead of `DATABASE_URL` (env key contract mismatch).
- Hypothesis B: `.env` file not loaded into process environment.
  - Command: `python -c "from app.main import app"`
  - Observation: `database.py` lacked explicit `load_dotenv()` invocation.
- Fix: Renamed `DB_URL` to `DATABASE_URL` in `api/.env` and added `load_dotenv()` in `api/app/database.py`.
- Verification proof: `python -c "from app.main import app"` executed with status code 0 and printed `BUG 1 FIXED: Service imports successfully!`.

## Bug 2: Pagination Is Broken
- Symptom: Duplicate items across pagination page boundaries (`ID 10` appeared on both page 1 and page 2).
- Hypothesis A: Off-by-one error in `offset` calculation formula.
  - Command: Tested `GET /api/admin/links?page=1&limit=10` vs `page=2&limit=10`
  - Observation: `offset = (page - 1) * limit - 1` produced offset 9 for page 2, overlapping item 10.
- Hypothesis B: Unstable `ORDER BY` sorting causing non-deterministic page boundaries.
  - Command: Inspected `db.query(Link).order_by(Link.id.asc())`
  - Observation: Order BY ID was stable; offset math was the sole root cause.
- Fix: Corrected offset formula in `api/app/main.py` to `offset = (page - 1) * limit`.
- Verification proof: Tested `page=1` `[1..5]`, `page=2` `[6..10]`, `page=3` `[11..15]` with zero overlap (`set()`).
