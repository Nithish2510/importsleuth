"""A reporting module that depends on the public service and domain model."""

from .models import Shipment
from .service import create_shipment


def render_quote(shipment: Shipment) -> str:
    quote = create_shipment(shipment)
    return f"{quote.tracking_code}: {quote.price:.2f} in {quote.delivery_days} days"
