"""Turn one messy legacy value into one clean value, or say clearly why that is impossible.

Rule: never guess. A wrong value that looks right is far more expensive than a missing one,
because nobody goes looking for it.
"""
from __future__ import annotations

import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

DATE_FORMATS = ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%d-%b-%Y %H:%M", "%Y%m%d%H%M%S")

STATUS = {
    "N": "placed", "NEW": "placed", "P": "paid", "PAID": "paid", "PICK": "picking", "PK": "picking",
    "PKD": "packed", "PACKED": "packed", "S": "shipped", "SHP": "shipped", "SHIPPED": "shipped",
    "D": "delivered", "DLV": "delivered", "DELIVERED": "delivered",
    "C": "cancelled", "CXL": "cancelled", "CANCELLED": "cancelled", "R": "returned", "RTN": "returned",
}
CATEGORY = {"ELEC": "Electronics", "KITC": "Kitchen", "APPA": "Apparel", "TOYS": "Toys", "HOME": "Home"}


def parse_date(text: str | None) -> datetime:
    value = (text or "").strip()
    for pattern in DATE_FORMATS:
        try:
            # %b matches 'Nov', so 'NOV' becomes 'Nov' first. title() leaves digits alone.
            return datetime.strptime(value.title(), pattern)
        except ValueError:
            continue
    raise ValueError(f"unreadable date {text!r}")


def parse_paise(text: str | int | float | None) -> int:
    """'₹1,299.00', 'Rs. 1,299.00' and ' 1299.00 ' all become 129900."""
    cleaned = re.sub(r"(?i)rs\.?|₹|,|\s", "", str(text if text is not None else ""))
    try:
        rupees = Decimal(cleaned)  # Decimal, not float: float(4.35) * 100 is 434.99999999999994
    except InvalidOperation:
        raise ValueError(f"unreadable amount {text!r}") from None
    paise = rupees * 100
    if paise != paise.to_integral_value():
        raise ValueError(f"amount {text!r} has more than two decimals")
    return int(paise)


def parse_status(text: str | None) -> str:
    key = (text or "").strip().upper()
    if key not in STATUS:
        raise ValueError(f"unknown order status {text!r}")
    return STATUS[key]
