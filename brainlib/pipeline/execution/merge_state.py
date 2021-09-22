from dataclasses import dataclass


@dataclass
class MergeState:
    """Contains the information how much input values are already collected and how much are required."""

    required_inputs: int
    """How many inputs are necessary"""
    existing_inputs: int = 0
    """How many inputs are already available"""
