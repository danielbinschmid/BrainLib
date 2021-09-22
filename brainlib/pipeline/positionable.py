from dataclasses import dataclass
from typing import Optional


@dataclass
class Position:
    """Position of a Node, used by the web ui"""

    x: float
    """x coordinate of the position"""
    y: float
    """y coordinate of the position"""


class Positionable:
    """entity which can be positioned in the web UI"""

    position: Optional[Position] = None
    """position of the positionable node"""
