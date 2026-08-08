# SkillSwap - Module 03 Risk-First Build Plan

## 1. Work Item Risk Annotations Matrix

| Item ID | Work Item Name | Risk Score (1-5) | Risk Types | Spike Required? | Risk Rationale |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **WI-07** | Payment Gateway & Escrow Split | **5 / 5** | Integration, Novelty | **YES (2h Spike)** | Third-party Stripe Connect API, 15% platform split, webhooks, refund idempotency. Highest integration unknown. |
| **WI-06** | Slot Reservation & Booking Engine | **4 / 5** | Novelty, Integration | **YES (2h Spike)** | Concurrent time-slot locking, double-booking race conditions under high traffic. |
| **WI-12** | Telemetry & Multi-City Analytics | **4 / 5** | Scale, Architectural | No | Multi-city location queries across 5 timezones; scaling data models early prevents major refactor later. |
| **WI-05** | Search & Discovery API | **3 / 5** | Scale | No | <200ms latency requirement under target load; category filtering performance. |
| **WI-04** | Admin Vetting Workflow (Minimal) | **3 / 5** | Novelty, Process | No | State machine transitions (Pending -> Approved -> Active / Rejected). |
| **WI-09** | Cancellation & Refund Service | **3 / 5** | Business Rules, Integration | No | Policy floor calculations, automated escrow refunds via Stripe. |
| **WI-01** | Core Auth & Database Schema | **2 / 5** | Dependency | No | Well-understood JWT/Postgres pattern, but high foundation dependency risk. |
| **WI-02** | Provider Listings Model | **2 / 5** | Dependency | No | Standard CRUD data model; foundational dependency for search and booking. |
| **WI-03** | Provider Availability Engine | **2 / 5** | Novelty | No | Recurring time slot generator logic. |
| **WI-08** | Notification Engine | **2 / 5** | Integration | No | Mailgun/SendGrid email integration (soft dependency). |
| **WI-10** | Review & Rating System | **1 / 5** | None | No | Standard post-session star rating aggregation. |
| **WI-11** | Dispute Resolution Ops | **1 / 5** | Process | No | Admin UI form for manual refund overrides. |

---

## 2. Top 3 Highest Risk Items & Retired Unknowns

1. **WI-07: Payment Gateway & Escrow Split (Score 5 - Integration Risk):**
   * *Unknown Retired:* Can Stripe Connect handle holding funds in escrow and disbursing an automated 15% platform fee cut upon completion?
   * *Mitigation:* Conduct a 2-hour time-boxed Stripe Connect spike in Sprint 0.
2. **WI-06: Slot Reservation & Booking Engine (Score 4 - Novelty Concurrency Risk):**
   * *Unknown Retired:* How to prevent double-booking race conditions when two users click "Book" at the exact same millisecond?
   * *Mitigation:* Implement Redis-based optimistic locking or database row locks (`SELECT FOR UPDATE`).
3. **WI-12: Telemetry & Multi-City Analytics (Score 4 - Scale Risk):**
   * *Unknown Retired:* Will single-city queries break when expanded to 5 cities across different timezones within 6 months?
   * *Mitigation:* Include explicit `city_id` and UTC timezone columns in `WI-01` and `WI-02` schemas from Day 1.

---

## 3. Risk-First Build Sequence (Respecting DAG Hard Dependencies)

```
[WI-01: Core Auth] ──> [WI-02: Listings Model] ──> [SPIKE: Payment & Escrow] ──> [SPIKE: Slot Concurrency] ──> ...
```

| Order | Item ID | Work Item Name | Target Sprint | Justification |
| :---: | :--- | :--- | :---: | :--- |
| **1** | **WI-01** | Core Auth & DB Schema | Sprint 1 | **Root Foundation:** Unblocks all downstream models. Includes `city_id` and UTC fields for scale. |
| **2** | **WI-02** | Provider Listings Model | Sprint 1 | **Foundation Dependency:** Required by both Booking Engine and Payment Processing. |
| **3** | **SPIKE-01** | Stripe Connect Escrow Spike | Sprint 1 (End) | **Scout High Risk (WI-07):** 2-hour time-boxed spike to verify Stripe Connect escrow & fee split API before building UI. |
| **4** | **WI-03** | Provider Availability Engine | Sprint 2 | **Required for Booking:** Defines available time slot grids. |
| **5** | **SPIKE-02** | Slot Concurrency Lock Spike | Sprint 2 (Mid) | **Scout High Risk (WI-06):** Test Redis locking to guarantee 0 double-bookings under concurrent traffic spikes. |
| **6** | **WI-06** | Slot Reservation & Booking Engine | Sprint 2 (End) | **Critical Path Core:** Builds actual booking state engine backed by verified concurrency locking. |
| **7** | **WI-07** | Payment Gateway & Escrow Split | Sprint 3 | **Retire Highest Risk:** Production implementation of payment capture based on SPIKE-01 findings. |
| **8** | **WI-05** | Search & Discovery API | Sprint 3 | **High Business Value:** Built in parallel branch once `WI-02` listing models land; optimized for <200ms latency. |
| **9** | **WI-04** | Admin Review Tool (Minimal) | Sprint 4 | **Unblock Vetting:** Minimal approval interface on critical path to activate provider listings. |
| **10** | **WI-09** | Cancellation & Refund Service | Sprint 4 | **Financial Risk Retirement:** Wire cancellation policy floor to verified refund API. |
| **11** | **WI-08** | Notification & Webhook Engine | Sprint 5 | **Soft Dependency:** Asynchronous email receipt dispatch. |
| **12** | **WI-10** | Review & Rating System | Sprint 5 | **Low Risk Endpoint:** Post-booking review submission and user flagging. |
| **13** | **WI-11** | Dispute Resolution Ops (Full) | Sprint 6 | **Ops Endpoint:** Admin override tools for customer service. |
| **14** | **WI-12** | Multi-City Telemetry | Sprint 6 | **Scale Endpoint:** Multi-city audit telemetry and revenue dashboards. |
