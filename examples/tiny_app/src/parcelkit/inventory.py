"""In-memory stock lookup for packaging supplies."""

from .models import Shipment


def has_box_for(shipment: Shipment) -> bool:
    """Example policy: heavier parcels need a reinforced carton."""
    return shipment.weight_kg <= 30
