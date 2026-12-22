from datetime import date, timedelta

import pytest

from delivery import add_business_days, calculate_delivery_dates


def test_business_days():
    assert add_business_days(date(2027, 2, 1), 3) == date(2027, 2, 4)


def test_weekend_skipped():
    assert add_business_days(date(2027, 2, 5), 3) == date(2027, 2, 10)


def test_express_delivery_dates():
    today = date.today()
    monday = today + timedelta(days=7 - today.weekday())

    arrival_from, arrival_to = calculate_delivery_dates(monday, "DE", "express")

    assert arrival_from == monday + timedelta(days=1)
    assert arrival_to == monday + timedelta(days=3)


def test_past_dispatch_date():
    yesterday = date.today() - timedelta(days=1)

    with pytest.raises(ValueError):
        calculate_delivery_dates(yesterday, "FR", "standard")


def test_weekend_dispatch():
    today = date.today()
    monday = today + timedelta(days=7 - today.weekday())
    saturday = monday + timedelta(days=5)

    with pytest.raises(ValueError):
        calculate_delivery_dates(saturday, "FR", "standard")


def test_unsupported_delivery_service():
    today = date.today()
    monday = today + timedelta(days=7 - today.weekday())

    with pytest.raises(ValueError):
        calculate_delivery_dates(monday, "GB", "express")
