# System-Level Context Document

## Architecture Overview
- **Framework:** FastAPI (Python 3.10+) using Pydantic for validation and SQLAlchemy declarative ORM for persistence.
- **Project Structure:** All core logic lives in `api/app/`:
  - `main.py`: FastAPI application router and HTTP endpoints.
  - `models.py`: SQLAlchemy database models inheriting from `Base`.
  - `schemas.py`: Pydantic data schemas (`BaseModel`).
  - `services.py`: Core domain logic and DB helper functions.
  - `database.py`: SQLAlchemy session engine and `get_db` dependency.
  - `logger.py`: Structured JSON logger with `sanitize_value()` newline escaping.

## Coding Conventions
- **Naming:**
  - Python variables & functions: `snake_case` (e.g. `record_click`, `get_team_by_id`).
  - Models & Classes: `PascalCase` (e.g. `Team`, `TeamMember`, `ClickEvent`).
  - Table names: plural `snake_case` (e.g. `teams`, `team_members`).
- **Timestamps:**
  - Always use explicit UTC: `DateTime(timezone=True)` in models with default `datetime.now(timezone.utc)`.
- **Error Response Format (STRICT):**
  - All errors MUST raise standard FastAPI `HTTPException`:
    ```python
    raise HTTPException(status_code=400, detail="Team name is required.")
    ```
  - Standard JSON response emitted by FastAPI:
    ```json
    { "detail": "Team name is required." }
    ```
  - Standard HTTP Status Codes:
    - `201 Created`: Resource creation (`POST /teams`).
    - `400 Bad Request`: Validation failure or duplicate resource (`raise HTTPException(status_code=400, detail=...)`).
    - `401 Unauthorized`: Missing or invalid auth header (`raise HTTPException(status_code=401, detail=...)`).
    - `403 Forbidden`: Insufficient role permissions (`raise HTTPException(status_code=403, detail=...)`).
    - `404 Not Found`: Missing resource (`raise HTTPException(status_code=404, detail=...)`).
    - `500 Internal Error`: Unexpected server exception (`raise HTTPException(status_code=500, detail=...)`).
  - **Do NOT return custom JSON dictionaries like `{"status": "error", ...}` manually.**

## Guardrails & Constraints
1. **NO Third-Party Packages:** Do not add dependencies to `requirements.txt`.
2. **Reuse Database Session:** Always inject `db: Session = Depends(get_db)`.
3. **No File Overwrites Outside Scope:** Do NOT touch `api/app/logger.py` or existing `Link` / `ClickEvent` logic.
