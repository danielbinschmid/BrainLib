from __future__ import annotations
from typing import Any
from brainlib.pipeline import OutputProperty, OutputAdapter


class DynamicSplitMarkerStack:
    """Stack of DynamicSplitMarkers

    Defines the dynamic split state of a Node or Adapter
    """

    markers: list[DynamicSplitMarker]
    """Stack of markers which represent the dynamic split state. Order is important as it represents the order of the splits"""

    def __init__(self):
        """Creates a new DynamicSplitMarker

        Sets markers to an empty list
        """
        self.markers = []

    def __copy__(self) -> DynamicSplitMarkerStack:
        """Copies this DynamicSplitMarkerStack

        Does not copy the markers

        Returns:
            A copy of this DynamicSplitMarkerStack
        """

        copied = DynamicSplitMarkerStack()
        copied.markers = self.markers.copy()
        return copied

    def __eq__(self, other: Any):
        if type(other) != type(self):
            return False
        if len(self.markers) != len(other.markers):
            return False
        else:
            for self_marker, other_marker in zip(self.markers, other.markers):
                if self_marker != other_marker:
                    return False
            return True

    def __str__(self):
        return str([str(marker) for marker in self.markers])

    def is_sub(self, sub: DynamicSplitMarkerStack) -> bool:
        """Checks if the provided DynamicSplitMarkerStack is a substack of this

        Sub is a substack if all DynamicSplitMarkers are at the same position.

        Args:
            sub: the DynamicSplitMarkerStack to check

        Returns:
            True if sub is a substack, otherwise False
        """
        if len(sub.markers) > len(self.markers):
            return False
        else:
            for self_marker, sub_marker in zip(self.markers, sub.markers):
                if self_marker != sub_marker:
                    return False
            return True


class DynamicSplitMarker:
    """Marker representing a dynamic split

    A dynamic split is defined by the property of which the
    output is splitted
    """

    prop: OutputProperty
    """The property which defines the dynamic split. Must not be changed"""

    def __init__(self, prop: OutputProperty):
        """Creates a new DynamicSplitMarker

        Args:
            prop: The OutputProperty which is split and therefore defines the dynamic split
        """
        self.prop = prop

    @property
    def adapter(self) -> OutputAdapter:
        """The OutputAdapter of the property"""
        return self.prop.adapter

    @property
    def property_name(self) -> str:
        """The name of the property"""
        return self.prop.identifier

    def __eq__(self, other: Any) -> bool:
        if type(other) != type(self):
            return False
        return (
            self.adapter == other.adapter and self.property_name == other.property_name
        )

    def __str__(self):
        return self.property_name
