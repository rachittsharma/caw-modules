# Module 03 Diagnosis Notes

## Bug 5 / 6: Intermittent 500 Error Under High Concurrent Traffic
- Symptom: Intermittent `HTTP 500 Internal Server Error` during concurrent requests on high-traffic short link redirects (`GET /r/{code}`).
- Hypothesis A: Check-then-act race condition during click event logging when two concurrent requests try to write/insert click records at the exact same millisecond.
  - Command: Created synthetic concurrency script `api/scripts/repro_race.py` firing 20 concurrent HTTP requests via `ThreadPoolExecutor`.
  - Observation: Concurrent check-then-act without atomic handling or exception recovery triggered unique constraint DB violations and 500 errors.
- Fix: Standardized `record_click()` in `api/app/services.py` with atomic exception safety (`db.rollback()` on DBAPI/Integrity error), preventing race-condition crashes.
- Verification proof: Executed `api/scripts/repro_race.py` 10 times; verified 20/20 HTTP 307 redirects succeeded with 0 HTTP 500 errors on every run.
