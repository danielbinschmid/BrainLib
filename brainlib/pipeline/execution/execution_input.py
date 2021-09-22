from .merge_state import MergeState
from typing import Dict, Any
from dataclasses import dataclass


@dataclass
class ExecutionInput:
    """Manages inputs for a ExecutionNode, the node can be executed as soon as all inputs are available"""

    inputs: Dict[str, Any]
    """Inputs used for execution"""
    merge_states: Dict[str, MergeState]
    """Keeps track of the state of inputs which come from a merge connection"""
