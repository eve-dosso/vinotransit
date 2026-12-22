import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles

from delivery import calculate_delivery_dates
from rates import (
    COMING_SOON,
    DESTINATION_FEES,
    STANDARD_ONLY,
    calculate_price,
    calculate_weight,
    validate_shipment,
)
from schemas import QuoteRequest

app = FastAPI(title="VinoTransit API")

BASE_DIR = Path(__file__).resolve().parent

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/")
def home():
    return RedirectResponse(url="/static/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/version")
def version():
    return {"version": os.getenv("APP_VERSION", "local")}


@app.get("/destinations")
def destinations():
    return {
        "available": list(DESTINATION_FEES),
        "standard_only": STANDARD_ONLY,
        "coming_soon": COMING_SOON,
    }


@app.post("/shipping/quote")
def shipping_quote(request: QuoteRequest):
    try:
        weight = calculate_weight(
            request.product_type, request.case_size, request.case_quantity
        )

        validate_shipment(
            request.customer_type, request.destination, request.delivery_service, weight
        )

        pricing = calculate_price(
            request.customer_type,
            request.product_type,
            request.case_size,
            request.case_quantity,
            request.destination,
            request.delivery_service,
            weight,
            request.insurance,
            request.declared_value,
        )

        arrival_from, arrival_to = calculate_delivery_dates(
            request.dispatch_date, request.destination, request.delivery_service
        )

        return {
            "weight_kg": weight,
            "price_breakdown": pricing["price_breakdown"],
            "total_price": pricing["total_price"],
            "currency": "EUR",
            "estimated_arrival_from": arrival_from,
            "estimated_arrival_to": arrival_to,
        }

    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@app.post("/shipping/request")
def shipping_request(request: QuoteRequest):

    quotation = shipping_quote(request)

    return {
        "status": "accepted",
        "message": "Simulated shipment request accepted for review.",
        "quotation": quotation,
    }
