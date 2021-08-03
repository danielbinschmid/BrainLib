from dataclasses import dataclass


@dataclass
class MergeState:
    """Contains the information how much input values are already collected and how much are required."""

    required_inputs: int
    existing_inputs: int = 0
