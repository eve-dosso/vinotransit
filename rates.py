# Shipping destination fees in euros
DESTINATION_FEES = {
    "FR": 5.00,
    "BE": 9.00,
    "NL": 12.00,
    "DE": 12.00,
    "ES": 15.00,
    "LU": 14.00,
    "GB": 25.00,
    "CH": 28.00,
}

COMING_SOON = ["PT", "IT"]
STANDARD_ONLY = ["GB", "CH"]


# Weight per case in kilograms
CASE_WEIGHTS = {
    "wine": {
        3: 4.5,
        6: 9.0,
        12: 18.0,
    },
    "champagne": {
        3: 5.5,
        6: 11.0,
        12: 22.0,
    },
}


# Protective packaging cost per case in euros
PACKAGING_FEES = {
    "wine": {
        3: 2.00,
        6: 3.00,
        12: 6.00,
    },
    "champagne": {
        3: 3.00,
        6: 4.50,
        12: 9.00,
    },
}


# Maximum shipment weight per customer type
WEIGHT_LIMITS = {
    "individual": 60,
    "professional": 150,
}


# Transportation
PRICE_PER_KG = 1.50
EXPRESS_FEE = 12.00
EXPRESS_MAX_WEIGHT = 25


# Professional discount
PRO_DISCOUNT_THRESHOLD = 50
PRO_DISCOUNT_RATE = 0.10


# Shipment insurance
INSURANCE_RATE = 0.02
MIN_INSURANCE_FEE = 5.00
MAX_DECLARED_VALUE = 2000.00


# Calculing total weight: calculate_weight()
def calculate_weight(product_type: str, case_size: int, case_quantity: int) -> float:

    weight_per_case = CASE_WEIGHTS[product_type][case_size]
    total_weight = weight_per_case * case_quantity

    return total_weight


# check shipment acceptance: validate_shipment()


def validate_shipment(
    customer_type: int, destination: str, delivery_service: str, weight_kg: float
) -> None:

    if destination not in DESTINATION_FEES:
        raise ValueError("Unsupported destination")

    max_weight = WEIGHT_LIMITS[customer_type]

    if weight_kg > max_weight:
        raise ValueError("Shipment exceeds customer weight limit")

    if delivery_service == "express":
        if destination in STANDARD_ONLY:
            raise ValueError("Express delivery is unavailable for this destination")

        if weight_kg > EXPRESS_MAX_WEIGHT:
            raise ValueError("Shipment exceeds express weight limit")


# insurance fee calculation: calculate_insurance()
def calculate_insurance(insurance: bool, declared_value: float | None) -> float:

    if not insurance:
        return 0.0

    if declared_value is None or declared_value <= 0:
        raise ValueError("A positive declared value is required")

    if declared_value > MAX_DECLARED_VALUE:
        raise ValueError("Declared value exceeds insurance limit")

    insurance_fee = declared_value * INSURANCE_RATE

    return round(max(insurance_fee, MIN_INSURANCE_FEE), 2)


# calculation shipping price: calculate_price():


def calculate_price(
    customer_type: str,
    product_type: str,
    case_size: int,
    case_quantity: int,
    destination: str,
    delivery_service: str,
    weight_kg: float,
    insurance: bool,
    declared_value: float | None,
) -> dict:
    destination_fee = DESTINATION_FEES[destination]

    transportation = weight_kg * PRICE_PER_KG

    packaging = PACKAGING_FEES[product_type][case_size] * case_quantity

    if delivery_service == "express":
        express = EXPRESS_FEE
    else:
        express = 0.0

    insurance_fee = calculate_insurance(insurance, declared_value)

    if customer_type == "professional" and weight_kg >= PRO_DISCOUNT_THRESHOLD:
        discount = transportation * PRO_DISCOUNT_RATE
    else:
        discount = 0.0

    total_price = (
        destination_fee
        + transportation
        + packaging
        + express
        + insurance_fee
        - discount
    )

    return {
        "price_breakdown": {
            "destination_fee": destination_fee,
            "transportation": transportation,
            "packaging": packaging,
            "express": express,
            "insurance": insurance_fee,
            "discount": discount,
        },
        "total_price": round(total_price, 2),
    }
