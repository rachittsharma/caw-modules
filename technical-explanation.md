# Technical Explanation: REST-to-GraphQL Migration

## Decision Summary
ShopStream is migrating its public-facing API from REST to GraphQL over an 8-week period to eliminate 15 redundant single-purpose endpoints, reduce frontend network overhead by 40%, and accelerate feature delivery across our web and mobile applications.

---

## Why We Chose This
* **The REST Limitation:** REST (Representational State Transfer) is like a restaurant with a fixed menu—when a client requests an endpoint, the server returns a fixed data payload, even if 80% of those fields are unnecessary for that specific mobile screen.
* **The GraphQL Solution:** GraphQL is a flexible query language that functions like a buffet—it allows web and mobile clients to request *only* the specific data fields they need in a single HTTP request.
* **Elimination of Custom Endpoints:** Currently, backend engineers spend 30% of every sprint building custom "aggregation endpoints" to stitch data together for mobile screens. GraphQL delegates data shaping to the client, eliminating the need for these single-purpose endpoints.
* **Evaluated Alternatives:** We evaluated keeping REST with a dedicated Backend-for-Frontend (BFF) translation service, but rejected it because adding another microservice layer introduces unnecessary operational deployment complexity.

---

## Risks and Mitigations
1. **Query Performance at Scale:**
   * *Risk:* Deeply nested GraphQL queries can trigger heavy database joins.
   * *Mitigation:* The backend team will enforce query complexity limits and depth caps on the GraphQL gateway.
2. **Caching Complexity:**
   * *Risk:* Unlike REST endpoints which use fixed URLs, GraphQL uses HTTP POST requests with query bodies, making standard HTTP caching harder.
   * *Mitigation:* We are implementing persisted queries and Redis response-caching at the GraphQL resolver layer.
3. **Team Onboarding & Learning Curve:**
   * *Risk:* Two of the three dedicated engineers are new to GraphQL.
   * *Mitigation:* We have pair-programming sessions scheduled for Sprint 1 and established a internal GraphQL pattern guide.

---

## What This Means for Priya
* **Simultaneous Operations:** The legacy REST API (47 endpoints) and new GraphQL schema will run concurrently during the 8-week migration window.
* **No Orphaned REST Code:** You do not need to build new REST aggregation endpoints for upcoming mobile features; all new feature endpoints will be authored as GraphQL schema resolvers.
* **Onboarding Ramp:** You will be paired with Alex (Senior Backend Engineer) for your first two weeks to learn our GraphQL schema architecture and resolver testing patterns.

---

## Next Steps
1. **Repository Setup (Day 1):** Clone the `shopstream-graphql-gateway` repository and follow the setup guide in `README.md` to run the local GraphQL playground.
2. **Architecture Sync (Tuesday 10:00 AM):** Join the 30-minute GraphQL architecture sync with Alex to review our schema mutation conventions.
3. **First Ticket Assignment (Wednesday):** Pick up ticket `GRAPHQL-104` (Migrate User Profile Resolver) under Alex's guidance.
