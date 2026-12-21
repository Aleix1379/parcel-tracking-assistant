from fastapi import FastAPI

from app.data import SHIPMENTS

app = FastAPI(title="Parcel Tracking Assistant")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/shipments/{carrier}/{tracking_id}")
def get_shipment(carrier: str, tracking_id: str):
    shipment = SHIPMENTS[(carrier, tracking_id)]
    return shipment
