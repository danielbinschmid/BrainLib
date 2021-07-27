from .merge_state import MergeState
from typing import Dict, Any
from dataclasses import dataclass


@dataclass
class ExecutionInput:
    """The"""

    inputs: Dict[str, Any]
    merge_states: Dict[str, MergeState]
