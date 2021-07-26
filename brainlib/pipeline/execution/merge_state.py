@dataclass
class MergeState:
    """Contains the information how much input values are already collected and how much are required."""

    required_inputs: int
    existing_inputs: int

    def __init__(self, required_inputs: int, existing_inputs: int = 0):
        self.required_inputs = required_inputs
        self.existing_inputs = existing_inputs
