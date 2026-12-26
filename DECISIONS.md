# Decisions and learning log

Interview material. One entry per meaningful decision, failure or delegation. Keep entries short and concrete: numbers
over adjectives.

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

- **Decision:** Use 404 when the app works well but does not find the information, and 503 when the service is
  unavailable. A 500 is only a generic server error. The spec uses 404 and 503.
- **Why:** If an outage returned 404, the user would believe the shipment does not exist, when we simply could not check
  it. The assistant would repeat that wrong answer with confidence. A 503 says "try again later", and it is not a bug in
  our code, so a 500 would be wrong.
- **How I measured it:** Two tests.
  `test_unknown_shipment_returns_404` requests /shipments/fastparcel/FP000000000, which does not exist, and expects
  a 404.
  `test_source_failure_returns_503` uses a fake source that always fails and expects a 503.

### 2026-12-23 · Put the shipment source behind an interface

- **Decision:** Use a class that implements `ShipmentSource`. It allows changing the source, which helps with testing,
  since we can use an implementation that raises an error or connects to a database.
- **Why:** In the tests we override the dependency `get_source` using
  `app.dependency_overrides[get_source] = get_unavailable_source`, so we don't need to modify the backend code. We don't
  need tricks to make the API fail, and we can raise errors and test them, like an unavailable server (503).
  When we stop using hardcoded data and use a database, we will not need to modify the backend code. We just create a
  class that implements `ShipmentSource` and change `get_source`.
- **How I measured it:**
    - `test_source_failure_returns_503` uses a fake source that always fails and expects a 503. It is only possible
      because the route depends on the interface.
    - After the refactor the 6 existing tests still passed, such as `test_get_delivered_shipment_returns_200`, so the
      behavior did not change.

### 2026-12-23 · Return errors as a flat {error, message} body

- **Decision:** Our error responses have two fields. `error` is a machine-readable code, so a frontend can render a
  helpful message to the user, and clients must rely on this field to manage the UI. `message` explains the problem and
  gives more information to understand it.
- **Why:** One field is used by the clients (apps) to decide how to inform the user, and the other helps the developer
  of the client to understand the errors. The body is flat (`{"error": ..., "message": ...}`, not `{"detail": {...}}`)
  because that is the contract in the spec, it is simpler for the client to read, and it does not tie clients to
  FastAPI's default wrapper. A custom exception handler sends it for every error.
- **How I measured it:**
    - `test_errors_use_error_shape` ensures the errors only have the fields `error` and `message`.

### 2026-12-24 · The list endpoint sorts in the route, not in the source

- **Context:** `GET /shipments` must return shipments sorted by `tracking_id` ascending. The source interface got a new
  method, `list_all`.
- **Options:** (a) sort inside `MockShipmentSource.list_all`; (b) give `list_all` an optional sort parameter; (c) sort
  in the route.
- **Decision:** (c). The order is part of the API contract, so the route guarantees it whatever order the source
  returns. `list_all` just returns what the source has. I added one sentence to the spec first: "The API guarantees this
  order whatever order the data source returns."
- **Why:** With (a) or (b), a future source (database, carrier API) that forgets or ignores the sort silently breaks the
  promise to clients. With (c) the guarantee lives in one place, and the test can use a fake that returns data out of
  order. (b) would be a fair choice with a database, where `ORDER BY` is cheap, but the route would still need to
  enforce the order.
- **What failed / surprised me:** `test_get_shipments_empty` passed on its first run, because the route already returned
  the list unchanged, so it was never red. I checked that it can fail by mutating the fake and then the route: it went
  red both times. `test_list_shipments_returns_all_seeds` was also never red, because I wrote the draft route first.
- **How I measured it:** `test_get_shipments_sorted` failed with
  `['FP987654321', 'FP123456789'] != ['FP123456789', 'FP987654321']` before the route sorted, then passed. 15 tests
  pass.
- **Delegated to Claude?** Yes: the sort in the route and the sorted and empty tests were written by Claude after I
  asked for them. I can explain why the sort belongs in the route (see Why), but I did not write that code.

### 2026-12-24 · TDD red-then-green
- **Context:** Test Driven Development means writing the tests first. The test fails because the implementation is not done (red), then I write the implementation and the test passes (green). I applied it to the endpoint that gets the list of shipments, `/shipments`.
- **Decision:** From now on I write the test first and run it before the implementation. I only accept a red result if the test fails for the right reason, for example a wrong status code or a wrong order, and not because of a typo or an import error. Then I write the smallest implementation that makes it green.
- **What failed / surprised me:** Two tests were never red. `test_list_shipments_returns_all_seeds` passed the first time because I had already written a draft `/shipments` route while debugging. `test_get_shipments_empty` passed the first time because the route returned the source list unchanged. `test_source_failure_returns_503` was a proper red: before I overrode `get_source` the real source answered 200 instead of 503.
- **How I measured it:**
  - `test_source_failure_returns_503` overrides `get_source` with a source that always fails. It checks that the status is 503 and the `error` is `source_unavailable`. It was red before the override.
  - `test_errors_use_error_shape` checks that the body has only the fields `error` and `message`, and that `message` is a string.
  - Mutation check: I changed `"source_unavailable"` to `"x"` in the route. Both tests failed, because the error must be `source_unavailable`. I restored it. This shows the tests can fail.
  - An `autouse` fixture clears `app.dependency_overrides` between tests, so a fake source does not leak.

### 2026-12-26 · First eval case: a grader can fail in two directions
- **Context:** I built the eval case `missing_carrier_asks`. If a user asks about a shipment with only a tracking id, the assistant must not call `get_shipment`, because the carrier is required and missing. The answer must ask the user for the carrier, so `answer_must_contain_all` has `carrier` and `?`, and `answer_must_not_contain_any` has `not exist` and `not found`. Since an LLM is not deterministic, the checks cannot compare an exact text like a normal unit test. They check properties of the answer instead.
- **Decision:** A grader checks both what the answer must contain and what it must never contain. Before I trust it, I run a few good answers and a few bad answers through it, to look for false positives (a bad answer passes) and false negatives (a good answer fails).
- **What failed / surprised me:** Two failures, in opposite directions.
  - False positive: with `answer_must_contain_any: ["which", "carrier"]`, this wrong answer passed: "The carrier shipment which tracking is FP123456789 does not exists." The check only looked for words that should be present.
  - False negative: after I changed the check to `"what carrier"`, a good answer such as "Which carrier is it?" failed, because the check was too specific and the LLM can say the same thing in different ways.
- **How I measured it:** The case has two answer checks. `answer_must_contain_all` (`carrier` and `?`) verifies that the answer asks about the carrier. `answer_must_not_contain_any` (`not exist`, `not found`) verifies that the answer does not say the shipment is missing. There is no grader yet, so Claude ran five answers through the two checks with a small script: the three good answers ("Which carrier is it?", "Can you tell me the carrier?", "What carrier are you using?") passed, and the two bad ones ("...does not exists." and "The carrier delivered your parcel yesterday.") failed. `must_not_call` is not checked yet.
