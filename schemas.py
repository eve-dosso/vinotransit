from datetime import date
from typing import Literal

from pydantic import BaseModel, Field

# the information received from the customer: QuoteRequest


class QuoteRequest(BaseModel):
    customer_type: Literal["individual", "professional"]
    product_type: Literal["champagne", "wine"]
    case_size: Literal[3, 6, 12]
    case_quantity: int = Field(ge=1)
    destination: str = Field(min_length=2, max_length=2)
    dispatch_date: date
    delivery_service: Literal["standard", "express"]
    insurance: bool = False
    declared_value: float | None = Field(default=None, ge=0)
    company_name: str | None = None


# the different components of the calculated price: PriceBreeakdown


class PriceBreakdown(BaseModel):
    destination_fee: float
    transportation: float
    packaging: float
    express: float
    insurance: float
    discount: float


# the complete quotation returned to the customer: QuoteResponse


class QuoteResponse(BaseModel):
    weight_kg: float
    price_breakdown: PriceBreakdown
    total_price: float
    currency: str = Field(default="EUR")
    estimated_arrival_from: date
    estimated_arrival_to: date
