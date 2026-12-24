import re
from operator import itemgetter
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.data import SUPPORTED_CARRIERS
from app.sources import ShipmentNotFound, ShipmentSource, SourceUnavailable, get_source

app = FastAPI(title="Parcel Tracking Assistant")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/shipments")
def get_shipments(
    source: Annotated[ShipmentSource, Depends(get_source)],
):
    try:
        shipments = source.list_all()
    except SourceUnavailable:
        raise HTTPException(
            status_code=503,
            detail={
                "error": "source_unavailable",
                "message": "The shipment source is currently unavailable.",
            },
        )

    return sorted(shipments, key=itemgetter("tracking_id"))


@app.get("/shipments/{carrier}/{tracking_id}")
def get_shipment(
    carrier: str,
    tracking_id: str,
    source: Annotated[ShipmentSource, Depends(get_source)],
):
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
                "message": "Expected 'FP' followed by 9 digits, for example "
                "FP123456789.",
            },
        )

    try:
        shipment = source.get(carrier, tracking_id)
    except ShipmentNotFound:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "shipment_not_found",
                "message": "No shipment found for the given carrier and tracking ID.",
            },
        )
    except SourceUnavailable:
        raise HTTPException(
            status_code=503,
            detail={
                "error": "source_unavailable",
                "message": "The service is not available.",
            },
        )

    return shipment
