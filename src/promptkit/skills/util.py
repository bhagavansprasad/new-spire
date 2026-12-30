"""Small numeric helpers shared by skills."""
from __future__ import annotations

from decimal import Decimal, InvalidOperation


def dec(value) -> Decimal:
    """Decimal from any Fusion amount; NULL / junk -> 0.

    Accepts a comma-formatted money string too ("1,234.56") so a formatted
    value fed back in never silently becomes 0.
    """
    if value is None or value == "":
        return Decimal("0")
    if isinstance(value, Decimal):
        return value
    try:
        if isinstance(value, str):
            value = value.replace(",", "").strip()
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return Decimal("0")


def money(value: Decimal) -> str:
    """1,234.56 — the printed money shape used in every answer."""
    return f"{value:,.2f}"


def num(value: Decimal) -> float:
    """A JSON-friendly number (rounded to 2 dp)."""
    return float(round(value, 2))


def safe_str(value) -> str:
    return "" if value is None else str(value)
