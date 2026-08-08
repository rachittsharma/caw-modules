# Team Collaboration Task Tree

## Task Overview & Dependency Graph
- **Task 1:** Team & Membership Data Models (`models.py`, `schemas.py`) [Dependencies: None]
- **Task 2:** Team CRUD Service & Endpoints (`services.py`, `main.py`) [Dependencies: Task 1]
- **Task 3:** Invitation Data Model & Token Generator (`models.py`, `services.py`) [Dependencies: Task 1]
- **Task 4:** Send Team Invitation Endpoint (`POST /teams/{id}/invitations`) [Dependencies: Task 2, Task 3]
- **Task 5:** Accept & Revoke Invitation Endpoints (`POST /invitations/{token}/accept`) [Dependencies: Task 4]
- **Task 6:** Role-Based Access Control (RBAC) Middleware (`app/auth.py`) [Dependencies: Task 2]
- **Task 7:** Real-Time Activity Feed Log Event Generator [Dependencies: Task 2, Task 5]
- **Task 8:** Compliance Audit Log Handler & Endpoint [Dependencies: Task 6, Task 7]

## Critical Path
`Task 1 -> Task 2 -> Task 3 -> Task 4 -> Task 5 -> Task 6 -> Task 8`
- Total Sequential Chain: 7 dependent nodes.

## Riskiest Task
- **Task 6 (RBAC Authorization Enforcement & Privilege Analysis):** Highest risk of security vulnerabilities (BOLA/IDOR), role escalation, or missing checks on protected team endpoints.

---

## Interface Contracts

### Contract: Task 1 -> Task 2 (Team Models to Team Endpoints)
- **Task 1 Produces:**
  - SQLAlchemy `Team` model (`teams` table: `id`, `name`, `description`, `created_at`).
  - SQLAlchemy `TeamMember` model (`team_members` table: `id`, `team_id`, `user_id`, `role`, `joined_at`).
  - Role enum values: `"owner"`, `"admin"`, `"member"`, `"viewer"`.
- **Task 2 Expects:**
  - `Team` and `TeamMember` models exist in `api/app/models.py`.
  - Creating a team automatically inserts a `TeamMember` with `role='owner'`.
- **Shared Agreement:** Both tasks use `team_members` join table for role-based queries.

### Contract: Task 3 -> Task 4 (Invitation Model to Send Invitation Route)
- **Task 3 Produces:**
  - `TeamInvitation` model (`team_invitations` table: `id`, `team_id`, `email`, `role`, `token`, `status`, `expires_at`, `created_at`).
  - Token generator `generate_invitation_token()` returning a 44-character string.
- **Task 4 Expects:**
  - `TeamInvitation` model and token generator available in `services.py`.
- **Shared Agreement:** Invitations use `status='pending'` and 7-day UTC expiration (`expires_at`).

---

## Detailed Task Definitions & First 3 Prompts

### Task 1: Team & Membership Data Models
- **Context Needed:** `api/app/models.py`, `api/app/database.py`
- **Expected Output:** New SQLAlchemy models `Team` and `TeamMember` in `api/app/models.py` and Pydantic schemas in `api/app/schemas.py`.
- **Acceptance Criteria:** `python -c "from app.models import Team, TeamMember; print(Team.__tablename__, TeamMember.__tablename__)"` returns `teams team_members`.
- **Dependencies:** None.

#### Full Prompt Text (Task 1):
```text
Create the `Team` and `TeamMember` SQLAlchemy database models in `api/app/models.py` and matching Pydantic schemas in `api/app/schemas.py`.

Requirements:
1. `Team` model attributes: `id` (Integer PK), `name` (String(100), non-nullable), `description` (String(255), nullable), `created_at` (DateTime with UTC timezone, default=datetime.now(timezone.utc)).
2. `TeamMember` model attributes: `id` (Integer PK), `team_id` (ForeignKey to `teams.id`), `user_id` (ForeignKey to `users.id` or String), `role` (Enum/String: 'owner', 'admin', 'member', 'viewer'), `joined_at` (DateTime UTC).
3. Follow the existing declarative `Base` pattern in `api/app/models.py` and timezone-aware `datetime.now(timezone.utc)` defaults.
4. In `api/app/schemas.py`, add `TeamCreate`, `TeamResponse`, and `TeamMemberResponse` Pydantic models.
5. Do NOT modify existing `Link` or `ClickEvent` models. Do NOT add third-party dependencies.
```

---

### Task 2: Team Service & CRUD API Endpoints
- **Context Needed:** Interface Contract Task 1->2, `api/app/models.py`, `api/app/services.py`, `api/app/main.py`, `api/app/schemas.py`
- **Expected Output:** `create_team()`, `get_team()`, `list_teams()` in `services.py` and `POST /teams`, `GET /teams/{id}` in `main.py`.
- **Acceptance Criteria:** `POST /teams` with `{"name": "Engineering"}` returns `201 Created` with team ID.
- **Dependencies:** Task 1.

#### Full Prompt Text (Task 2):
```text
Implement Team CRUD service functions in `api/app/services.py` and HTTP endpoints in `api/app/main.py`.

Requirements:
1. Use the existing `Team` and `TeamMember` models from `api/app/models.py`.
2. Add `create_team(db, team_data, owner_id)` and `get_team_by_id(db, team_id)` to `api/app/services.py`.
3. Automatically insert the creating user into `TeamMember` with `role='owner'` inside the same DB transaction.
4. In `api/app/main.py`, add routes:
   - `POST /teams`: Creates a team and returns HTTP 201 Created (`TeamResponse`).
   - `GET /teams/{id}`: Returns team details or HTTP 404 Not Found if missing.
5. Follow existing SQLAlchemy session dependency `get_db` and Pydantic validation error patterns in `main.py`.
```

---

### Task 3: Invitation Data Model & Token Generator
- **Context Needed:** Interface Contract Task 3->4, `api/app/models.py`, `api/app/services.py`
- **Expected Output:** `TeamInvitation` model in `models.py` and `generate_invite_token()` in `services.py`.
- **Acceptance Criteria:** `TeamInvitation` table exists; token generation returns secure 32-character string.
- **Dependencies:** Task 1.

#### Full Prompt Text (Task 3):
```text
Add the `TeamInvitation` model to `api/app/models.py` and token generation logic to `api/app/services.py`.

Requirements:
1. `TeamInvitation` model: `id` (Integer PK), `team_id` (ForeignKey `teams.id`), `email` (String(255), required), `role` (String, default='member'), `token` (String(64), unique, indexed), `status` (String: 'pending', 'accepted', 'revoked', 'expired'), `expires_at` (DateTime UTC), `created_at` (DateTime UTC).
2. In `api/app/services.py`, add `generate_invitation_token()` using `secrets.token_urlsafe(32)` returning a 44-character URL-safe token.
3. Add `create_invitation(db, team_id, email, role)` setting 7-day UTC expiration (`datetime.now(timezone.utc) + timedelta(days=7)`).
4. Do NOT send emails or modify existing routes in this task.
```
