import pytest

from rates import (
    calculate_insurance,
    calculate_price,
    calculate_weight,
    validate_shipment,
)


@pytest.mark.parametrize(
    "product, size, quantity, expected",
    [
        ("wine", 6, 2, 18.0),
        ("champagne", 3, 3, 16.5),
        ("champagne", 12, 2, 44.0),
        ("wine", 12, 3, 54.0),
    ],
)
def test_calculate_weight(product, size, quantity, expected):
    assert calculate_weight(product, size, quantity) == expected


@pytest.mark.parametrize(
    "customer, destination, service, weight",
    [
        ("individual", "FR", "standard", 60),
        ("professional", "DE", "standard", 150),
        ("individual", "FR", "express", 25),
    ],
)
def test_valid_shipment(customer, destination, service, weight):
    assert validate_shipment(customer, destination, service, weight) is None


@pytest.mark.parametrize(
    "customer, destination, service, weight",
    [
        ("individual", "FR", "standard", 61),
        ("professional", "DE", "standard", 151),
        ("individual", "FR", "express", 26),
        ("individual", "CH", "express", 10),
        ("individual", "GB", "express", 10),
        ("individual", "PT", "standard", 10),
        ("individual", "IT", "standard", 10),
        ("individual", "US", "standard", 10),
    ],
)
def test_invalid_shipment(customer, destination, service, weight):
    with pytest.raises(ValueError):
        validate_shipment(customer, destination, service, weight)


@pytest.mark.parametrize(
    "insurance, declared_value, expected",
    [
        (False, None, 0.0),
        (True, 100, 5.0),
        (True, 500, 10.0),
        (True, 2000, 40.0),
    ],
)
def test_insurance(insurance, declared_value, expected):
    assert calculate_insurance(insurance, declared_value) == expected


@pytest.mark.parametrize("declared_value", [None, 0, -100, 2001])
def test_invalid_insurance(declared_value):
    with pytest.raises(ValueError):
        calculate_insurance(True, declared_value)


def test_individual_quotation():
    result = calculate_price(
        "individual", "champagne", 6, 2, "DE", "express", 22, True, 500
    )

    assert result["total_price"] == pytest.approx(76.00)
    assert result["price_breakdown"]["discount"] == 0
    assert result["price_breakdown"]["insurance"] == 10


def test_professional_quotation():
    result = calculate_price(
        "professional", "wine", 12, 3, "DE", "standard", 54, False, None
    )

    assert result["total_price"] == pytest.approx(102.90)
    assert result["price_breakdown"]["discount"] == pytest.approx(8.10)


@pytest.mark.parametrize(
    "customer, weight, expected_discount",
    [
        ("professional", 49, 0.0),
        ("professional", 50, 7.50),
        ("individual", 50, 0.0),
    ],
)
def test_discount_threshold(customer, weight, expected_discount):
    result = calculate_price(
        customer, "wine", 6, 1, "FR", "standard", weight, False, None
    )

    assert result["price_breakdown"]["discount"] == pytest.approx(expected_discount)
