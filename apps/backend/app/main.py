import re

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.data import SHIPMENTS, SUPPORTED_CARRIERS

app = FastAPI(title="Parcel Tracking Assistant")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/shipments/{carrier}/{tracking_id}")
def get_shipment(carrier: str, tracking_id: str):
    if carrier not in SUPPORTED_CARRIERS:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "carrier_not_found",
                "message": f"Carrier '{carrier}' is not supported.",
            },
        )

    if not re.fullmatch(r"FP[0-9]{9}", tracking_id):
        raise HTTPException(
            status_code=422,
            detail={
                "error": "invalid_tracking_id",
                "message": "Expected 'FP' followed by 9 digits, for example FP123456789.",
            },
        )

    shipment = SHIPMENTS.get((carrier, tracking_id))

    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "shipment_not_found",
                "message": "No shipment found for the given carrier and tracking ID.",
            },
        )

    return shipment
