from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse

from app.data import SHIPMENTS

app = FastAPI(title="Parcel Tracking Assistant")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content=exc.detail)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/shipments/{carrier}/{tracking_id}")
def get_shipment(carrier: str, tracking_id: str):
    # shipment = SHIPMENTS[(carrier, tracking_id)]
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
