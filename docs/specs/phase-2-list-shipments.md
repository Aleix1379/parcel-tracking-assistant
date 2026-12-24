# List shipments API

## Goal
Provide a read-only endpoint that returns the list of shipments. It serves mock data from one fictional carrier (`fastparcel`).

## Contract

### Endpoint
`GET /shipments`

### Response 200

Returns a JSON array of shipment objects, sorted by `tracking_id` ascending. The API guarantees this order whatever order the data source returns. An empty list `[]` is a valid response when there are no shipments, not an error. Each item uses the same schema as the single-shipment `Response 200` (snake_case, ISO 8601 dates with UTC offset, `null` for unknown values, `delivered_at` set if and only if `status` is `delivered`, and `events` ordered newest first):

- `status` (text, required): one of `in_transit`, `delivered`, `failed_attempt`, `unknown`
- `carrier` (object, required)
  - `code` (text, required): carrier code (for example, `fastparcel`)
  - `name` (text, required)
  - `service` (text, nullable)
  - `tracking_url` (text, required)
- `tracking_id` (text, required)
- `estimated_delivery` (object, nullable): `null` when the carrier gives no estimate
  - `from` (text, required)
  - `to` (text, required)
- `delivered_at` (text, nullable): set if and only if `status` is `delivered`
- `last_checked_at` (text, required): when this data was last fetched from the source
- `events` (list, required): tracking history, newest first, may be empty
  - `occurred_at` (text, required)
  - `description` (text, required)
  - `location` (text, nullable)

#### Example

```json
[
  {
    "status": "delivered",
    "tracking_id": "FP123456789",
    "carrier": {
      "code": "fastparcel",
      "name": "FastParcel",
      "service": "Express 24",
      "tracking_url": "https://fastparcel.example/track/FP123456789"
    },
    "estimated_delivery": {
      "from": "2026-12-14T09:00:00+01:00",
      "to": "2026-12-14T19:00:00+01:00"
    },
    "delivered_at": "2026-12-14T09:40:00+01:00",
    "last_checked_at": "2026-12-14T11:25:00+01:00",
    "events": [
      {
        "occurred_at": "2026-12-14T09:40:00+01:00",
        "description": "Delivered to recipient",
        "location": "Barcelona"
      },
      {
        "occurred_at": "2026-12-14T07:55:00+01:00",
        "description": "Out for delivery",
        "location": "Barcelona"
      }
    ]
  },
  {
    "status": "failed_attempt",
    "tracking_id": "FP987654321",
    "carrier": {
      "code": "fastparcel",
      "name": "FastParcel",
      "service": null,
      "tracking_url": "https://fastparcel.example/track/FP987654321"
    },
    "estimated_delivery": null,
    "delivered_at": null,
    "last_checked_at": "2026-12-14T10:15:00+01:00",
    "events": [
      {
        "occurred_at": "2026-12-14T10:00:00+01:00",
        "description": "Delivery attempt failed: recipient unavailable",
        "location": "Barcelona"
      }
    ]
  }
]
```

## Failures
Every error response uses the same JSON body:

- `error` (text, required): a stable, machine-readable code in snake_case
- `message` (text, required): a human-readable explanation

```json
{
  "error": "source_unavailable",
  "message": "The service is not available."
}
```

Clients must rely on `error` and the HTTP status, never on `message`.

### Failure cases

| When it happens | HTTP status | `error` |
| --- | --- | --- |
| The data source cannot be queried (error or timeout). | 503 | `source_unavailable` |

This endpoint takes no parameters, so there are no validation errors (422) and no "not found" errors (404). An empty list is a valid 200 response, not an error.

## Out of scope
- Database, authentication, notifications.
- Real carriers: the data is mock data from the fictional carrier `fastparcel`.
- Other endpoints: get shipment and adding shipments are not part of this spec.
- Caching, rate limiting, pagination, filtering and other sort orders.

## Checks

Each check is a pytest test against the API. The data source is a mock that tests can configure to fail.

| Test | Request | Expected |
| --- | --- | --- |
| `test_list_shipments_returns_all_seeds` | `GET /shipments`| 200; a list with 2 items, `FP123456789` and `FP987654321`, and each item has all the required fields. |
| `test_get_shipments_sorted` | `GET /shipments`| 200; a list of shipments sorted by `tracking_id` ascending. |
| `test_get_shipments_empty`| `GET /shipments` | 200; an empty list |
| `test_source_failure_returns_503` | valid request while the mock source fails | 503; `error` is `source_unavailable`; `error` differs from `shipment_not_found`. |
| `test_errors_use_error_shape` | one request per failure case | body has exactly `error` and `message`, both text. |