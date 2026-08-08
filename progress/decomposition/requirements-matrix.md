# SkillSwap - Requirements Extraction Matrix

## Overview
Categorized requirements extracted from the 3-paragraph SkillSwap product specification through Verb, Qualifier, and Silence analytical passes.

---

## Requirements Matrix

### 👤 USER STAKEHOLDER

| ID | Requirement Statement | Type | Source | Explicit/Implicit | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-USR-01** | Users must be able to browse service providers filtered by category. | Functional | Para 1 | Explicit | High |
| **REQ-USR-02** | Users can view provider profiles displaying aggregate rating scores and reviews. | Functional | Para 1 | Explicit | High |
| **REQ-USR-03** | Users can select available time slots and complete payments via integrated payment gateway. | Functional | Para 1 | Explicit | High |
| **REQ-USR-04** | Search results and directory queries must return within 200ms ("feel instant") under target load. | Quality Attribute | Para 1 | Explicit | High |
| **REQ-USR-05** | Users receive automated confirmation emails containing booking details and receipt. | Functional | Para 1 | Explicit | High |
| **REQ-USR-06** | Users can cancel bookings subject to the provider's configured cancellation policy. | Functional | Para 1 | Explicit | Medium |
| **REQ-USR-07** | Users must authenticate via email/password or OAuth prior to confirming a time slot booking. | Functional | Para 1 | Implicit | High |

---

### 🛠️ PROVIDER STAKEHOLDER

| ID | Requirement Statement | Type | Source | Explicit/Implicit | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-PRV-01** | Providers can configure custom time slot availability, pricing, and service descriptions. | Functional | Para 2 | Explicit | High |
| **REQ-PRV-02** | Providers have a dashboard displaying upcoming bookings, total earnings, and customer reviews. | Functional | Para 2 | Explicit | High |
| **REQ-PRV-03** | Platform automatically retains a 15% commission on all completed bookings. | Constraint | Para 2 | Explicit | High |
| **REQ-PRV-04** | Providers can flag users for no-shows or policy violations. | Functional | Para 2 | Explicit | High |
| **REQ-PRV-05** | New provider profiles require mandatory admin vetting and verification before going live. | Constraint | Para 2 | Explicit | High |
| **REQ-PRV-06** | Providers can set structured cancellation policy tiers (e.g. 24h full refund, 12h partial refund). | Functional | Para 1/2 | Implicit | Medium |

---

### ⚙️ PLATFORM & OPS STAKEHOLDER

| ID | Requirement Statement | Type | Source | Explicit/Implicit | Confidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **REQ-OPS-01** | Architecture must support a single-city deployment initially with scaling capacity for thousands of users. | Quality Attribute | Para 3 | Explicit | High |
| **REQ-OPS-02** | Multi-city architecture must support deployment across 5 distinct geographic cities within 6 months. | Constraint | Para 3 | Explicit | High |
| **REQ-OPS-03** | Operations team requires an internal workflow to handle and resolve customer-provider disputes. | Functional | Para 3 | Explicit | High |
| **REQ-OPS-04** | Admin dashboard allows staff to approve or reject pending provider onboarding applications. | Functional | Para 2/3 | Explicit | High |
| **REQ-OPS-05** | System must capture audit telemetry and analytics events across all user and provider transactions. | Quality Attribute | Para 3 | Explicit | High |

---

## ❓ Ambiguities & Open PM Questions

### 1. Cancellation & Refund Financial Mechanics
> **Question for PM:** *"Does the 15% platform commission get refunded to the user or retained by the platform when a booking is canceled within the allowable refund window?"*

### 2. Timezone & Multi-City Localization
> **Question for PM:** *"When expanding to 5 cities across different timezones, should time slots be stored and rendered in UTC or in the provider's local city timezone?"*

### 3. Provider Payout Schedule & Escrow
> **Question for PM:** *"Are provider payouts disbursed automatically via Stripe Connect immediately upon service completion, or on a weekly/monthly batch settlement schedule?"*

### 4. Double-Booking Concurrency Policy
> **Question for PM:** *"If two users submit payment for the exact same time slot simultaneously, does the platform hold the slot for 5 minutes during checkout or issue an immediate refund to the second buyer?"*
