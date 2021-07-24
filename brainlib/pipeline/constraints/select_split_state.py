from __future__ import annotations
from typing import Optional
from .select_marker import *
from .dynamic_split_marker import *


class SelectSplitState:
    """
    Manages the Split conditions and select conditions
    for Connections, Adapters and Nodes
    """

    select_marker_set_collection: Optional[SelectMarkerSetCollection]
    ignore_marker_set_collection: SelectMarkerSetCollection
    dynamic_split_marker_stack: Optional[DynamicSplitMarkerStack]

    def __init__(self):
        self.select_marker_set_collection = None
        self.dynamic_split_marker_stack = None
        self.ignore_marker_set_collection = SelectMarkerSetCollection()

    def __copy__(self) -> SelectSplitState:
        copied = SelectSplitState()
        copied.select_marker_set_collection = copy.copy(
            self.select_marker_set_collection
        )
        copied.dynamic_split_marker_stack = copy.copy(self.dynamic_split_marker_stack)
        return copied

    def __eq__(self, other: Any):
        if type(self) != type(other):
            return False
        else:
            return (
                self.select_marker_set_collection == other.select_marker_set_collection
                and self.ignore_marker_set_collection
                == other.ignore_marker_set_collection
                and self.dynamic_split_marker_stack == other.dynamic_split_marker_stack
            )

    def __str__(self):
        return str(
            (
                str(self.select_marker_set_collection),
                str(self.ignore_marker_set_collection),
                str(self.dynamic_split_marker_stack),
            )
        )
