from .merge_state import MergeState


@dataclass
class ExecutionInput:
    """The"""

    inputs: Dict[str, Any]
    merge_states: Dict[str, MergeState]

    def __init__(self, inputs: Dict[str, Any], merge_states: Dict[str, MergeState]):
        self.inputs = inputs
        self.merge_states = merge_states
