# Context Bundles for Team Collaboration Tasks

## Task 1 Context Bundle: Team & Membership Data Models
- **Files to Read:**
  1. `api/app/models.py` (SQLAlchemy model declarative patterns).
     - *Why:* Shows exact import style and `DateTime(timezone=True)` UTC defaults.
     - *If Omitted:* Agent might use naive datetimes or foreign ORM syntax.
  2. `api/app/database.py` (Base class declaration).
     - *Why:* Ensures models inherit from standard `Base`.
     - *If Omitted:* Agent creates isolated declarative base.
- **Files to Modify:**
  - `api/app/models.py`
  - `api/app/schemas.py`
- **Expected Output:**
  - New classes `Team` and `TeamMember` in `models.py`.
  - New schemas `TeamCreate`, `TeamResponse` in `schemas.py`.

---

## Task 2 Context Bundle: Team CRUD Service & Endpoints
- **Files to Read:**
  1. `api/app/models.py` (Task 1 output).
     - *Why:* Provides `Team` and `TeamMember` model schema definitions.
     - *If Omitted:* Agent assumes missing join table or invents incorrect column names.
  2. `api/app/main.py` (Existing route handlers).
     - *Why:* Shows `get_db` dependency injection and `HTTPException` error raising.
     - *If Omitted:* Agent writes custom route error wrapper.
- **Files to Modify:**
  - `api/app/services.py`
  - `api/app/main.py`
- **Expected Output:**
  - Functions `create_team()`, `get_team_by_id()` in `services.py`.
  - Endpoints `POST /teams` and `GET /teams/{id}` in `main.py`.

---

## Task 3 Context Bundle: Invitation Token Service
- **Files to Read:**
  1. `api/app/models.py` (Task 1 output).
     - *Why:* Shows `Team` model foreign key target.
     - *If Omitted:* Agent references invalid `teams` table column.
  2. `api/app/services.py` (Task 2 service functions).
     - *Why:* Shows atomic DB transaction handling and rollback patterns.
     - *If Omitted:* Agent omits atomic session handling.
- **Files to Modify:**
  - `api/app/models.py`
  - `api/app/services.py`
- **Expected Output:**
  - Model `TeamInvitation` in `models.py`.
  - Service `generate_invitation_token()` in `services.py`.
