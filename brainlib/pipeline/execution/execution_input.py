from .merge_state import MergeState


@dataclass
class ExecutionInput:
    """The"""

    inputs: Dict[str, Any]
    merge_states: Dict[str, MergeState]
