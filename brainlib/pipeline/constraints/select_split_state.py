from __future__ import annotations
from typing import Optional, Set
from .select_marker import *
from .dynamic_split_marker import *
from brainlib.pipeline import InputAdapter


class SelectSplitState:
    """Manages the Select and Split conditions for a Node

    Has a collection of SelectMarkerSets which represent all possible different select
    states, a SplitMarkerStack which represents the split state and a set of
    ignored secondary InputAdapters which can be ignored because they are self contained
    """

    select_marker_set_collection: Optional[SelectMarkerSetCollection]
    """The different Select conditions in which the Node can be invoked"""
    dynamic_split_marker_stack: Optional[DynamicSplitMarkerStack]
    """The split state of the Node"""
    ignored_adapters: Set[InputAdapter]
    """Set of secondary InputAdapters which are ignored because the loops are self contained"""

    def __init__(self):
        """Creates a new SelectSplitState"""

        self.select_marker_set_collection = None
        self.dynamic_split_marker_stack = None
        self.ignored_adapters = set()

    def __copy__(self) -> SelectSplitState:
        copied = SelectSplitState()
        copied.select_marker_set_collection = copy.copy(
            self.select_marker_set_collection
        )
        copied.dynamic_split_marker_stack = copy.copy(self.dynamic_split_marker_stack)
        copied.ignored_adapters = copy.copy(self.ignored_adapters)
        return copied

    def __eq__(self, other: Any):
        if type(self) != type(other):
            return False
        else:
            return (
                self.select_marker_set_collection == other.select_marker_set_collection
                and self.dynamic_split_marker_stack == other.dynamic_split_marker_stack
                and self.ignored_adapters == other.ignored_adapters
            )

    def __str__(self):
        return str(
            (
                str(self.select_marker_set_collection),
                str(self.dynamic_split_marker_stack),
            )
        )
