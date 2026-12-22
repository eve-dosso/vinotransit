from datetime import date, timedelta

DELIVERY_DAYS = {
    "FR": {"standard": (3, 3), "express": (1, 2)},
    "BE": {"standard": (2, 4), "express": (1, 2)},
    "NL": {"standard": (3, 5), "express": (1, 3)},
    "DE": {"standard": (3, 5), "express": (1, 3)},
    "ES": {"standard": (4, 6), "express": (2, 3)},
    "LU": {"standard": (3, 4), "express": (1, 2)},
    "GB": {"standard": (5, 8)},
    "CH": {"standard": (5, 8)},
}


def add_business_days(start_date: date, days: int) -> date:

    current_date = start_date
    days_added = 0

    while days_added < days:
        current_date = current_date + timedelta(days=1)

        if current_date.weekday() < 5:
            days_added += 1

    return current_date


def calculate_delivery_dates(
    dispatch_date: date, destination: str, delivery_service: str
) -> tuple[date, date]:

    if dispatch_date < date.today():
        raise ValueError("Dispatch date cannot be in the past")

    if dispatch_date.weekday() >= 5:
        raise ValueError("Weekend dispatch is unavailable")

    if destination not in DELIVERY_DAYS:
        raise ValueError("Unsupported destination")

    if delivery_service not in DELIVERY_DAYS[destination]:
        raise ValueError("Delivery service unavailable")

    min_days, max_days = DELIVERY_DAYS[destination][delivery_service]

    arrival_from = add_business_days(dispatch_date, min_days)
    arrival_to = add_business_days(dispatch_date, max_days)

    return arrival_from, arrival_to
