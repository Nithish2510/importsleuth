"""Right side of the intentional import cycle."""

from .left import left_label


def right_label() -> str:
    return "right"
