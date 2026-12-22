from typing import Protocol

from app.data import SHIPMENTS


class ShipmentNotFound(Exception):
    """The source was queried successfully, but the shipment does not exist."""


class SourceUnavailable(Exception):
    """The source could not be queried (error or timeout)."""


class ShipmentSource(Protocol):
    def get(self, carrier: str, tracking_id: str) -> dict:
        """Return the shipment, or raise ShipmentNotFound / SourceUnavailable."""
        ...


class MockShipmentSource(ShipmentSource):
    def get(self, carrier: str, tracking_id: str) -> dict:
        shipment = SHIPMENTS.get((carrier, tracking_id))

        if shipment is None:
            raise ShipmentNotFound()

        return shipment


class MockShipmentSourceUnavailable(ShipmentSource):
    def get(self, carrier: str, tracking_id: str) -> dict:
        raise SourceUnavailable


def get_source():
    return MockShipmentSource()


def get_unavailable_source():
    return MockShipmentSourceUnavailable()
