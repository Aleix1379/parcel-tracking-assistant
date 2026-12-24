import pytest

from app.main import app
from app.sources import get_source, get_unavailable_source


@pytest.fixture(autouse=True)
def reset_dependency_overrides():
    app.dependency_overrides.clear()
    yield
    app.dependency_overrides.clear()


def test_list_shipments_returns_all_seeds(client):
    response = client.get("/shipments")
    body = response.json()

    assert response.status_code == 200

    assert len(body) == 2
    assert body[0]["tracking_id"] == "FP123456789"
    assert body[1]["tracking_id"] == "FP987654321"

    for shipment in body:
        assert "status" in shipment
        assert "tracking_id" in shipment
        assert "carrier" in shipment
        assert "estimated_delivery" in shipment
        assert "delivered_at" in shipment
        assert "last_checked_at" in shipment
        assert "events" in shipment


class UnorderedSource:
    """Fake source that returns shipments in descending order on purpose."""

    def list_all(self) -> list[dict]:
        return [{"tracking_id": "FP987654321"}, {"tracking_id": "FP123456789"}]


class EmptySource:
    def list_all(self) -> list[dict]:
        return []


def test_get_shipments_sorted(client):
    app.dependency_overrides[get_source] = lambda: UnorderedSource()

    response = client.get("/shipments")
    body = response.json()

    assert response.status_code == 200
    assert [s["tracking_id"] for s in body] == ["FP123456789", "FP987654321"]


def test_get_shipments_empty(client):
    app.dependency_overrides[get_source] = lambda: EmptySource()

    response = client.get("/shipments")

    assert response.status_code == 200
    assert response.json() == []


def test_source_failure_returns_503(client):
    app.dependency_overrides[get_source] = get_unavailable_source
    response = client.get("/shipments")
    body = response.json()

    assert response.status_code == 503
    assert body["error"] == "source_unavailable"


def test_errors_use_error_shape(client):
    app.dependency_overrides[get_source] = get_unavailable_source
    ERROR_CASES = [
        {
            "path": "/shipments",
            "status": 503,
            "error": "source_unavailable",
        },
    ]

    for case in ERROR_CASES:
        response = client.get(case["path"])
        body = response.json()

        assert response.status_code == case["status"]
        assert body["error"] == case["error"]

        assert set(body) == {"error", "message"}
        assert isinstance(body["message"], str)


if __name__ == "__main__":
    print("\033[2J\033[3J\033[H", end="")  # clear the terminal
    raise SystemExit(pytest.main([__file__, "-q", "-s"]))
