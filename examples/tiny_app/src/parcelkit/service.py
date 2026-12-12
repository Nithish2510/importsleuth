"""Shipment creation service used by the example package."""

from .inventory import has_box_for
from .models import Quote, Shipment
from .pricing import quote_price


def create_shipment(shipment: Shipment) -> Quote:
    """Validate stock and return a basic delivery quote."""
    if not has_box_for(shipment):
        raise ValueError("parcel exceeds available packaging capacity")
    days = {"near": 1, "regional": 3, "far": 5}[shipment.zone]
    return Quote(shipment.tracking_code, quote_price(shipment), days)
