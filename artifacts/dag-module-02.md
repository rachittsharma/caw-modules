# SkillSwap - Module 02 DAG Dependency Mapping

## 1. Buildable Work Items (12 Items)

| Item ID | Work Item Name | Description | Related Requirements |
| :--- | :--- | :--- | :--- |
| **WI-01** | Database Schema & Core Auth | Database migrations, User/Role models, JWT authentication | REQ-USR-07, REQ-PRV-05 |
| **WI-02** | Provider Profile & Listings Model | Provider profile CRUD, category taxonomy, pricing & bio | REQ-USR-01, REQ-PRV-01 |
| **WI-03** | Provider Availability Engine | Time slot creation, recurring schedules, slot locking | REQ-PRV-01 |
| **WI-04** | Provider Onboarding & Admin Vetting | Document submission, admin vetting workflow & approval flags | REQ-PRV-05, REQ-OPS-04 |
| **WI-05** | Search & Discovery API | Category filtering, text search (<200ms latency), indexing | REQ-USR-01, REQ-USR-04 |
| **WI-06** | Slot Reservation & Booking Engine | Select time slot, double-booking prevention lock, booking state | REQ-USR-03 |
| **WI-07** | Payment Gateway & Escrow Split | Payment Intent capture, hold funds, 15% platform commission split | REQ-USR-03, REQ-PRV-03 |
| **WI-08** | Notification & Webhook Engine | Email receipt dispatch, booking reminders, provider webhooks | REQ-USR-05 |
| **WI-09** | Cancellation & Refund Service | Cancel booking, apply policy floor/tiers, execute refund flow | REQ-USR-06, REQ-PRV-06 |
| **WI-10** | Review & Rating System | Post-session star ratings, reviews, no-show user flagging | REQ-USR-02, REQ-PRV-04 |
| **WI-11** | Dispute Resolution Operations | Operations escalation workflow, dispute logging, admin refund overrides | REQ-OPS-03 |
| **WI-12** | Telemetry & Multi-City Analytics | Multi-city location tagging (5 cities), audit logs, revenue analytics | REQ-OPS-01, REQ-OPS-02, REQ-OPS-05 |

---

## 2. Visual Dependency Graph (Mermaid DAG)

```mermaid
graph TD
    classDef hard stroke:#e74c3c,stroke-width:2px;
    classDef soft stroke:#3498db,stroke-width:2px,stroke-dasharray: 5 5;

    WI01["WI-01: Core Auth & DB Schema"]
    WI02["WI-02: Provider Listings Model"]
    WI03["WI-03: Provider Availability Engine"]
    WI04["WI-04: Admin Vetting Workflow"]
    WI05["WI-05: Search & Discovery API"]
    WI06["WI-06: Booking Engine"]
    WI07["WI-07: Payment & Escrow Split"]
    WI08["WI-08: Notification Engine"]
    WI09["WI-09: Cancellation & Refunds"]
    WI10["WI-10: Reviews & Flagging"]
    WI11["WI-11: Dispute Resolution Ops"]
    WI12["WI-12: Multi-City Telemetry"]

    %% Hard Dependencies (Solid Lines)
    WI01 -->|Hard| WI02
    WI01 -->|Hard| WI03
    WI01 -->|Hard| WI04
    WI02 -->|Hard| WI05
    WI02 -->|Hard| WI06
    WI03 -->|Hard| WI06
    WI06 -->|Hard| WI07
    WI06 -->|Hard| WI09
    WI06 -->|Hard| WI10
    WI07 -->|Hard| WI11

    %% Soft Dependencies (Dashed Lines)
    WI06 -.->|Soft| WI08
    WI07 -.->|Soft| WI09
    WI01 -.->|Soft| WI12
```

---

## 3. Dependency Inventory & Edge Classification

* **Hard Dependencies (Must Exist Before Dependent Build Starts):**
  1. `WI-01 (Core Auth)` $\xrightarrow{\text{Hard}}$ `WI-02 (Listings Model)` — User tables must exist before provider profiles can reference user IDs.
  2. `WI-01 (Core Auth)` $\xrightarrow{\text{Hard}}$ `WI-03 (Availability)` — User authentication required for availability schedules.
  3. `WI-01 (Core Auth)` $\xrightarrow{\text{Hard}}$ `WI-04 (Admin Vetting)` — Auth role permissions required for admin vetting access.
  4. `WI-02 (Listings Model)` $\xrightarrow{\text{Hard}}$ `WI-05 (Search API)` — Search needs structured listing schema to index.
  5. `WI-02 (Listings Model)` $\xrightarrow{\text{Hard}}$ `WI-06 (Booking Engine)` — Bookings must reference valid provider listing IDs.
  6. `WI-03 (Availability)` $\xrightarrow{\text{Hard}}$ `WI-06 (Booking Engine)` — Booking engine requires time slot availability grid to lock slots.
  7. `WI-06 (Booking Engine)` $\xrightarrow{\text{Hard}}$ `WI-07 (Payment Gateway)` — Payment Intent requires confirmed booking ID and price.
  8. `WI-06 (Booking Engine)` $\xrightarrow{\text{Hard}}$ `WI-09 (Cancellation)` — Cancellations operate on existing booking records.
  9. `WI-06 (Booking Engine)` $\xrightarrow{\text{Hard}}$ `WI-10 (Review System)` — Reviews require completed booking validation.
  10. `WI-07 (Payment)` $\xrightarrow{\text{Hard}}$ `WI-11 (Dispute Resolution)` — Disputes require payment transaction IDs to issue overrides.

* **Soft Dependencies (Can Start Early with Stubs/Mocks):**
  1. `WI-06 (Booking Engine)` $\dashrightarrow{\text{Soft}}$ `WI-08 (Notifications)` — Notifications can be stubbed with mock event listeners.
  2. `WI-07 (Payment Gateway)` $\dashrightarrow{\text{Soft}}$ `WI-09 (Cancellation)` — Refund calculations can be tested against mock payment responses.
  3. `WI-01 (Core Auth)` $\dashrightarrow{\text{Soft}}$ `WI-12 (Multi-City Telemetry)` — Telemetry middleware can be initialized with mock context.

---

## 4. Entry Points & Endpoints Analysis

* **Entry Points (0 Incoming Dependencies):**
  * `WI-01: Core Auth & DB Schema` — The root foundation of the system.
* **Endpoints (0 Outgoing Dependencies):**
  * `WI-05: Search & Discovery API`
  * `WI-08: Notification Engine`
  * `WI-10: Reviews & Flagging`
  * `WI-11: Dispute Resolution Ops`
  * `WI-12: Multi-City Telemetry`

---

## 5. Critical Path & Parallel Track Analysis

* **Critical Path Chain (Longest Sequential Path):**
  $$\text{WI-01} \longrightarrow \text{WI-02/WI-03} \longrightarrow \text{WI-06} \longrightarrow \text{WI-07} \longrightarrow \text{WI-11}$$
  * *Total Depth:* 5 Sequential Stages.
* **Parallel Execution Branches:**
  * **Branch A (Search):** `WI-01 -> WI-02 -> WI-05` (Can run concurrently once WI-02 lands).
  * **Branch B (Vetting):** `WI-01 -> WI-04` (Can run independently of availability and search).
  * **Branch C (Notifications):** `WI-06 -.-> WI-08` (Can be built asynchronously in parallel).
