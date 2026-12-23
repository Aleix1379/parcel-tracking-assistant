# Decisions and learning log

Interview material. One entry per meaningful decision, failure or delegation. Keep entries short and concrete: numbers over adjectives.

## Template

### YYYY-MM-DD · Short title
- **Context:** what I was building.
- **Options:** what I considered.
- **Decision:** what I chose and why.
- **What failed / surprised me:**
- **How I measured it:** (eval score, test, latency, cost)
- **Delegated to Claude?** yes/no, and whether I can explain it.

## Log

### 2026-12-21 · Study mode set up
- **Context:** I can build projects with AI but could not explain RAG, evals, MCP or Python work in an interview.
- **Decision:** Claude acts as tutor (see CLAUDE.md); I write the core pieces and log decisions here.

### 2026-12-23 · 404 for a missing shipment, 503 for an unavailable source
- **Decision:** Use 404 when the app works well but does not find the information, and 503 when the service is unavailable. A 500 is only a generic server error. The spec uses 404 and 503.
- **Why:** If an outage returned 404, the user would believe the shipment does not exist, when we simply could not check it. The assistant would repeat that wrong answer with confidence. A 503 says "try again later", and it is not a bug in our code, so a 500 would be wrong.
- **How I measured it:** Two tests.
  `test_unknown_shipment_returns_404` requests /shipments/fastparcel/FP000000000, which does not exist, and expects a 404.
  `test_source_failure_returns_503` uses a fake source that always fails and expects a 503.

### 2026-12-23 · Put the shipment source behind an interface
- **Decision:** Use a class that implements `ShipmentSource`. It allows changing the source, which helps with testing, since we can use an implementation that raises an error or connects to a database.
- **Why:** In the tests we override the dependency `get_source` using `app.dependency_overrides[get_source] = get_unavailable_source`, so we don't need to modify the backend code. We don't need tricks to make the API fail, and we can raise errors and test them, like an unavailable server (503).
  When we stop using hardcoded data and use a database, we will not need to modify the backend code. We just create a class that implements `ShipmentSource` and change `get_source`.
- **How I measured it:**
  - `test_source_failure_returns_503` uses a fake source that always fails and expects a 503. It is only possible because the route depends on the interface.
  - After the refactor the 6 existing tests still passed, such as `test_get_delivered_shipment_returns_200`, so the behavior did not change.
