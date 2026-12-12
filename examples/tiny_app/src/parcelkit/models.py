"""Small domain records used by the parcel dispatch example."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Shipment:
    tracking_code: str
    weight_kg: float
    zone: str


@dataclass(frozen=True)
class Quote:
    tracking_code: str
    price: float
    delivery_days: int
