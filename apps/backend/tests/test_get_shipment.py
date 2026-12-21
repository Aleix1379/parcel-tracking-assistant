import pytest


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


if __name__ == "__main__":
    # Lets "Run Python File" work: start pytest on this file so pytest.ini is applied.
    raise SystemExit(pytest.main([__file__, "-q"]))
