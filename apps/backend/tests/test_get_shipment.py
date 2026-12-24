from datetime import datetime

import pytest

from app.main import app
from app.sources import get_source, get_unavailable_source


@pytest.fixture(autouse=True)
def reset_dependency_overrides():
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


def test_get_delivered_shipment_returns_200(client):
    response = client.get("/shipments/fastparcel/FP123456789")
    body = response.json()

    assert response.status_code == 200

    assert "status" in body
    assert "tracking_id" in body
    assert "carrier" in body
    assert "estimated_delivery" in body
    assert "delivered_at" in body
    assert "last_checked_at" in body
    assert "events" in body

    assert body["status"] == "delivered"
    assert body["delivered_at"] is not None


def test_get_failed_attempt_has_null_estimate(client):
    response = client.get("/shipments/fastparcel/FP987654321")
    body = response.json()

    assert response.status_code == 200
    assert body["status"] == "failed_attempt"
    assert body["delivered_at"] is None
    assert body["estimated_delivery"] is None


def test_events_are_newest_first(client):
    response = client.get("/shipments/fastparcel/FP123456789")
    body = response.json()

    assert response.status_code == 200

    events = body["events"]

    for index in range(len(events) - 1):
        current_date = datetime.fromisoformat(events[index]["occurred_at"])
        next_date = datetime.fromisoformat(events[index + 1]["occurred_at"])

        assert current_date >= next_date, (
            f"event {index} is older than event {index + 1}"
        )


def test_unknown_shipment_returns_404(client):
    response = client.get("/shipments/fastparcel/FP000000000")
    body = response.json()

    assert response.status_code == 404
    assert body["error"] == "shipment_not_found"


def test_unknown_carrier_returns_404(client):
    response = client.get("/shipments/unknowncarrier/FP123456789")
    body = response.json()

    assert response.status_code == 404
    assert body["error"] == "carrier_not_found"


def test_malformed_tracking_id_returns_422(client):
    response = client.get("/shipments/fastparcel/123")
    body = response.json()

    assert response.status_code == 422
    assert body["error"] == "invalid_tracking_id"


def test_source_failure_returns_503(client):
    app.dependency_overrides[get_source] = get_unavailable_source
    response = client.get("/shipments/fastparcel/FP123456789")
    body = response.json()

    assert response.status_code == 503
    assert body["error"] == "source_unavailable"


def test_response_carrier_code_matches_path(client):
    response = client.get("/shipments/fastparcel/FP123456789")
    body = response.json()

    assert response.status_code == 200
    assert body["carrier"]["code"] == "fastparcel"


def test_delivered_at_only_when_delivered(client):
    SEED_PATHS = [
        "/shipments/fastparcel/FP123456789",
        "/shipments/fastparcel/FP987654321",
    ]

    for path in SEED_PATHS:
        response = client.get(path)
        body = response.json()

        assert response.status_code == 200
        # TODO: if the status is "delivered", delivered_at is not None;
        #       otherwise delivered_at is None
        # assert body["status"] == "delivered" and body["delivered_at"] is not None
        if body["status"] == "delivered":
            assert body["delivered_at"] is not None
        else:
            assert body["delivered_at"] is None


def test_errors_use_error_shape(client):
    ERROR_CASES = [
        {
            "path": "/shipments/fastparcel/FP000000000",
            "status": 404,
            "error": "shipment_not_found",
        },
        {
            "path": "/shipments/unknowncarrier/FP123456789",
            "status": 404,
            "error": "carrier_not_found",
        },
        {
            "path": "/shipments/fastparcel/123",
            "status": 422,
            "error": "invalid_tracking_id",
        },
        {
            "path": "/shipments/fastparcel/fp123456789",
            "status": 422,
            "error": "invalid_tracking_id",
        },
        {
            "path": "/shipments/fastparcel/FP12345678",
            "status": 422,
            "error": "invalid_tracking_id",
        },
        {
            "path": "/shipments/fastparcel/FP1234567890",
            "status": 422,
            "error": "invalid_tracking_id",
        },
    ]

    for case in ERROR_CASES:
        response = client.get(case["path"])
        body = response.json()

        assert response.status_code == case["status"]
        assert body["error"] == case["error"]

        assert set(body) == {"error", "message"}


if __name__ == "__main__":
    print("\033[2J\033[3J\033[H", end="")  # clear the terminal
    raise SystemExit(pytest.main([__file__, "-q"]))
