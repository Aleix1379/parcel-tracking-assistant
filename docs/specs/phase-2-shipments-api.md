# Shipments API

## Goal
Provide a read-only endpoint that returns the status and tracking history of a single shipment, identified by carrier and tracking ID. It serves mock data from one fictional carrier (`fastparcel`).

## Contract

### Endpoint
`GET /shipments/{carrier}/{tracking_id}`

### Path parameters
- `carrier` (text, required): carrier code. The only supported value is `fastparcel`.
- `tracking_id` (text, required): the carrier's tracking number. For `fastparcel` it is `FP` followed by exactly 9 digits, for example `FP123456789`.

Both are validated before any lookup (see Failures).

### Response 200

Fields use snake_case. Dates are ISO 8601 with a UTC offset. A value that is unknown is `null`, never omitted.

- `status` (text, required): one of `in_transit`, `delivered`, `failed_attempt`, `unknown`
- `carrier` (object, required)
  - `code` (text, required): same value as the `carrier` path parameter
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

#### Example: delivered

```json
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
}
```

#### Example: failed delivery attempt

```json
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
```

## Failures

### Error shape
Every error response uses the same JSON body:

- `error` (text, required): a stable, machine-readable code in snake_case
- `message` (text, required): a human-readable explanation

```json
{
  "error": "shipment_not_found",
  "message": "No shipment found for the given carrier and tracking ID."
}
```

Clients must rely on `error` and the HTTP status, never on `message`.

### Failure cases

Validation runs in this order: carrier, then tracking ID format, then lookup. The first failing step decides the response.

| # | When it happens | HTTP status | `error` |
| --- | --- | --- | --- |
| 1 | `carrier` is not a supported carrier code. | 404 | `carrier_not_found` |
| 2 | `tracking_id` does not match the carrier's format (for `fastparcel`: `FP` + 9 digits). | 422 | `invalid_tracking_id` |
| 3 | The carrier and tracking ID are valid but no such shipment exists. | 404 | `shipment_not_found` |
| 4 | The data source cannot be queried (error or timeout). | 503 | `source_unavailable` |

Notes:
- Cases 3 and 4 must stay distinguishable: "this shipment does not exist" is not the same as "we could not check". The client must never treat an outage as a missing shipment.
- In case 4 the response never contains stale data presented as current.
- FastAPI's default validation error does not use the error shape above, so the API must override it to follow the shape.

## Out of scope
- Database, authentication, notifications.
- Real carriers: the data is mock data from the fictional carrier `fastparcel`.
- Other endpoints: listing shipments and adding shipments are not part of this spec.
- Caching, rate limiting and pagination.

## Checks

Each check is a pytest test against the API. The data source is a mock that tests can configure to fail.

| Test | Request | Expected |
| --- | --- | --- |
| `test_get_delivered_shipment_returns_200` | `GET /shipments/fastparcel/FP123456789` | 200; body contains every required field; `status` is `delivered`; `delivered_at` is not null. |
| `test_get_failed_attempt_has_null_estimate` | `GET /shipments/fastparcel/FP987654321` | 200; `status` is `failed_attempt`; `estimated_delivery` and `delivered_at` are `null`. |
| `test_events_are_newest_first` | `GET /shipments/fastparcel/FP123456789` | 200; `events` are in descending `occurred_at` order. |
| `test_response_carrier_code_matches_path` | `GET /shipments/fastparcel/FP123456789` | 200; `carrier.code` equals `fastparcel`. |
| `test_delivered_at_only_when_delivered` | every seed shipment | `delivered_at` is not null exactly when `status` is `delivered`. |
| `test_unknown_carrier_returns_404` | `GET /shipments/unknowncarrier/FP123456789` | 404; `error` is `carrier_not_found`. |
| `test_malformed_tracking_id_returns_422` | `GET /shipments/fastparcel/123` | 422; `error` is `invalid_tracking_id`. |
| `test_unknown_shipment_returns_404` | `GET /shipments/fastparcel/FP000000000` | 404; `error` is `shipment_not_found`. |
| `test_source_failure_returns_503` | valid request while the mock source fails | 503; `error` is `source_unavailable`; `error` differs from `shipment_not_found`. |
| `test_errors_use_error_shape` | one request per failure case | body has exactly `error` and `message`, both text. |
