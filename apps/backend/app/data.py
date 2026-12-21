SUPPORTED_CARRIERS = {"fastparcel"}

# Mock data for the shipments API. Keyed by (carrier, tracking_id).
SHIPMENTS = {
    ("fastparcel", "FP123456789"): {
        "status": "delivered",
        "tracking_id": "FP123456789",
        "carrier": {
            "code": "fastparcel",
            "name": "FastParcel",
            "service": "Express 24",
            "tracking_url": "https://fastparcel.example/track/FP123456789",
        },
        "estimated_delivery": {
            "from": "2026-12-14T09:00:00+01:00",
            "to": "2026-12-14T19:00:00+01:00",
        },
        "delivered_at": "2026-12-14T09:40:00+01:00",
        "last_checked_at": "2026-12-14T11:25:00+01:00",
        "events": [
            {
                "occurred_at": "2026-12-14T09:40:00+01:00",
                "description": "Delivered to recipient",
                "location": "Barcelona",
            },
            {
                "occurred_at": "2026-12-14T07:55:00+01:00",
                "description": "Out for delivery",
                "location": "Barcelona",
            },
        ],
    },
    ("fastparcel", "FP987654321"): {
        "status": "failed_attempt",
        "tracking_id": "FP987654321",
        "carrier": {
            "code": "fastparcel",
            "name": "FastParcel",
            "service": None,
            "tracking_url": "https://fastparcel.example/track/FP987654321",
        },
        "estimated_delivery": None,
        "delivered_at": None,
        "last_checked_at": "2026-12-14T10:15:00+01:00",
        "events": [
            {
                "occurred_at": "2026-12-14T10:00:00+01:00",
                "description": "Delivery attempt failed: recipient unavailable",
                "location": "Barcelona",
            },
        ],
    },
}
