# Module 02 Diagnosis Notes

## Bug 3: Request Logs Disappearing
- Symptom: Error logs appear in console/output without corresponding `INFO`-level request received or response sent lines.
- Hypothesis A: `LOG_LEVEL` environment variable is set to `ERROR` or `WARN` in the execution environment.
  - Command: Inspected `.env` -> `LOG_LEVEL=INFO`.
- Hypothesis B: Logger code hardcodes a `WARN` override that takes precedence over environment variables.
  - Command: Inspected `api/app/logger.py`.
  - Observation: `logger.py` had hardcoded `LOG_LEVEL = "WARN"` override.
- Fix: Removed hardcoded override in `api/app/logger.py` and configured logger to respect `os.getenv("LOG_LEVEL", "INFO")`.
- Verification proof: Executed `logger.info(...)` and verified structured JSON output containing `{"level": "info", "msg": "request received", "req_id": "r-100"}`.

## Bug 4: Timestamp Timezone Mismatch
- Symptom: Links created near midnight UTC occasionally fail lookups because naive local server datetimes were compared against UTC timestamps.
- Hypothesis A: Database stores naive datetimes without UTC timezone indicators, creating time boundary gaps during queries near midnight UTC.
  - Command: Inspected `api/app/models.py`.
  - Observation: Models used naive `datetime.utcnow` / local `datetime.now()` without explicit UTC timezone.
- Hypothesis B: Query filtering compares local database timestamps to UTC datetime parameters.
  - Command: Tested link creation timestamp representation in SQLite/PostgreSQL.
  - Observation: Naive timestamps caused multi-hour availability gaps near UTC midnight.
- Fix: Standardized all timestamps in `api/app/models.py` to explicit UTC using `DateTime(timezone=True)` and `datetime.now(timezone.utc)`.
- Verification proof: Created link record and verified created_at timestamp is explicitly stored and parsed in ISO 8601 UTC format (`+00:00`).
