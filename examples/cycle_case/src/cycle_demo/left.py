"""Left side of the intentional import cycle."""

from .right import right_label


def left_label() -> str:
    return "left:" + right_label()
