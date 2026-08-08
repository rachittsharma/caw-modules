# Architecture Summary

## 1. Folder Structure
- `api/app/`: Primary FastAPI service containing routes, database models, schemas, and services.
- `api/app/main.py`: Main application entry point, route definitions, health endpoints, admin endpoints, and short link redirects.
- `api/app/database.py`: SQLAlchemy engine initialization, `load_dotenv()` environment contract, session factory.
- `api/app/models.py`: SQLAlchemy models (`Link`, `ClickEvent`) with explicit UTC timestamps.
- `api/app/schemas.py`: Pydantic input/output validation schemas enforcing URL allowlists (`http://`, `https://`).
- `api/app/services.py`: Core domain services (short code generation, CRUD, atomic click tracking).
- `api/app/logger.py`: Structured JSON logger formatted with newline sanitization and environment log levels.
- `api/scripts/`: Automated integration test and reproduction scripts (`repro_race.py`, `module-03-verify-api.py`).
- `progress/`: Structured diagnostic artifacts and module postmortem evidence logs.

## 2. Data Models
- **`Link`**: `id` (PK, Int), `code` (Unique, String), `long_url` (String), `created_at` (DateTime with UTC timezone), `created_by` (String), `expires_at` (Nullable DateTime).
- **`ClickEvent`**: `id` (PK, Int), `link_id` (FK to `links.id`), `clicked_at` (DateTime with UTC timezone), `user_agent` (String), `referrer` (String), `ip_hash` (Sha256 String).

## 3. API Routes
- `GET /health`: Health check returning status OK.
- `POST /links`: Creates a shortened URL with input validation (`LinkCreate` schema).
- `GET /links`: Lists shortened URLs with offset pagination `(page - 1) * limit` and `ORDER BY id`.
- `GET /links/{id}`: Returns link details by numeric ID.
- `GET /r/{code}`: Handles URL redirection (`HTTP 307`) and atomic click tracking.
- `GET /api/admin/links`: Admin link enumeration.

## 4. Authentication & Security
- Environment contract via `DATABASE_URL` and `LOG_LEVEL`.
- Salted IP hashing (`SHA256(raw_ip + salt)`) for click tracking privacy.
- Sanitized log formatters escaping `\n` to prevent log injection.

## 5. Database Connection
- SQLite database (`sqlite:///./upsk_sdf.db`) / PostgreSQL compatible via SQLAlchemy session factory and declarative `Base`.
