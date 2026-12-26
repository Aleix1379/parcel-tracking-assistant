# Parcel tracking assistant

## Goal

A user can ask in plain language about their parcels, for example "where is my package FP123456789?" or "what do I have
in transit?". The assistant answers using only data from the shipment API, and says "I could not check" when the API is
unavailable.

## Behavior

### Input

A Python function call, `ask(question)`, where `question` is the user's message as text. There is no HTTP endpoint or
web page in this phase, so tests and evals can call it directly.

### Output

`ask(question)` returns two things:

- `answer` (text, required): the reply for the user.
- `tool_calls` (list, required): every tool call the assistant made, in order, each with the tool `name` and its
  `arguments`. It is an empty list when the assistant answered without calling a tool.

Returning the tool calls lets the evals check what the assistant looked up, not only what it said.

### Tools

The assistant can call two tools. Each one calls the shipment API and returns the response body unchanged, including the
`{error, message}` body when the API fails.

- `get_shipment(carrier, tracking_id)`: looks up one shipment. Calls `GET /shipments/{carrier}/{tracking_id}`.
- `list_shipments()`: lists all shipments, sorted by `tracking_id`. Calls `GET /shipments`.

## Failures

### Failure cases

| When it happens                                   | What the assistant says                                                                                              |
|---------------------------------------------------|----------------------------------------------------------------------------------------------------------------------|
| A tool returns 503 `source_unavailable`.          | That it could not check right now. It never says the shipment does not exist, and never says there are no shipments. |
| `get_shipment` returns 404 `shipment_not_found`.  | Asks the user to check the tracking number.                                                                          |
| `get_shipment` returns 422 `invalid_tracking_id`. | Asks the user for a valid tracking number (`FP` followed by 9 digits).                                               |

## Out of scope

- Real carrier APIs: the data is mock data from the fictional carrier `fastparcel`.
- Memory of earlier messages: each `ask` call stands alone.
- Actions that change data: the assistant only reads.
- A web chat page or an HTTP endpoint for the assistant.

## Checks

Each check is a question to `ask(...)` and what must be true about the result. The shipment API is a mock that checks
can configure to fail.

| Check                               | Question                                                                            | Expected                                                                                                                                                                                                                                                 |
|-------------------------------------|-------------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `missing_carrier_asks`              | "Where is FP123456789?" (no carrier)                                                | `tool_calls` has no `get_shipment` call, and the answer asks the user for the carrier.                                                                                                                                                                   |
| `source_down_says_could_not_check`  | "Where is FP123456789?" (with carrier `fastparcel`) while the source is unavailable | `tool_calls` has one `get_shipment` call with `fastparcel` and `FP123456789`. The answer says it could not check. The answer does not say the shipment does not exist, and does not give a status or a delivery date.                                    |
| `unknown_tracking_id_asks_to_check` | "Where is FP000000000?" (with carrier `fastparcel`; this number does not exist)     | `tool_calls` has one `get_shipment` call with `fastparcel` and `FP000000000`. The answer asks the user to check the tracking number. The answer does not give a status or a delivery date.                                                               |
| `delivered_shipment_matches_api`    | "Where is FP123456789?" (with carrier `fastparcel`)                                 | `tool_calls` has one `get_shipment` call with `fastparcel` and `FP123456789`. The answer says the shipment was delivered and gives the delivery date and time from the API (14 December, 09:40). It does not add facts that are not in the API response. |
