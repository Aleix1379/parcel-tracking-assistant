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

### 2026-12-23 · Return errors as a flat {error, message} body
- **Decision:** Our error responses have two fields. `error` is a machine-readable code, so a frontend can render a helpful message to the user, and clients must rely on this field to manage the UI. `message` explains the problem and gives more information to understand it.
- **Why:** One field is used by the clients (apps) to decide how to inform the user, and the other helps the developer of the client to understand the errors. The body is flat (`{"error": ..., "message": ...}`, not `{"detail": {...}}`) because that is the contract in the spec, it is simpler for the client to read, and it does not tie clients to FastAPI's default wrapper. A custom exception handler sends it for every error.
- **How I measured it:**
  - `test_errors_use_error_shape` ensures the errors only have the fields `error` and `message`.

### 2026-12-24 · The list endpoint sorts in the route, not in the source
- **Context:** `GET /shipments` must return shipments sorted by `tracking_id` ascending. The source interface got a new method, `list_all`.
- **Options:** (a) sort inside `MockShipmentSource.list_all`; (b) give `list_all` an optional sort parameter; (c) sort in the route.
- **Decision:** (c). The order is part of the API contract, so the route guarantees it whatever order the source returns. `list_all` just returns what the source has. I added one sentence to the spec first: "The API guarantees this order whatever order the data source returns."
- **Why:** With (a) or (b), a future source (database, carrier API) that forgets or ignores the sort silently breaks the promise to clients. With (c) the guarantee lives in one place, and the test can use a fake that returns data out of order. (b) would be a fair choice with a database, where `ORDER BY` is cheap, but the route would still need to enforce the order.
- **What failed / surprised me:** `test_get_shipments_empty` passed on its first run, because the route already returned the list unchanged, so it was never red. I checked that it can fail by mutating the fake and then the route: it went red both times. `test_list_shipments_returns_all_seeds` was also never red, because I wrote the draft route first.
- **How I measured it:** `test_get_shipments_sorted` failed with `['FP987654321', 'FP123456789'] != ['FP123456789', 'FP987654321']` before the route sorted, then passed. 15 tests pass.
- **Delegated to Claude?** Yes: the sort in the route and the sorted and empty tests were written by Claude after I asked for them. I can explain why the sort belongs in the route (see Why), but I did not write that code.
