"""A tiny deterministic price table."""

from .models import Shipment


ZONE_RATES = {"near": 3.5, "regional": 5.0, "far": 8.25}


def quote_price(shipment: Shipment) -> float:
    """Return a simple zone and weight based estimate."""
    return round(ZONE_RATES[shipment.zone] + shipment.weight_kg * 0.8, 2)
