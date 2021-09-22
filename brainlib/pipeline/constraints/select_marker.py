from __future__ import annotations
from typing import Optional, Any, List
import copy
from brainlib.pipeline import OutputProperty, OutputAdapter, Node


class SelectMarkerSetCollection:
    """List of SelectMarkerSets

    Defines the select state of a Property, Adapter or Node
    """

    marker_sets: List[SelectMarkerSet]
    """SelectMarkerSets foreach select case. Must be non-overlapping
    Order is not important"""

    def __init__(self):
        """Creates a new SelectMarkerSetCollection

        marker_sets are set to an empty list
        """
        self.marker_sets = []

    def add_marker_set(
        self,
        marker_set: SelectMarkerSet,
        ignore_markers: Optional[SelectMarkerSetCollection],
    ) -> None:
        """Adds a marker set and simplifies the existing ones if possible

        Adds a SelectMarkerSet if it is not already part (including subsets).
        If it is added, simplifies the existing sets.

        Args:
            marker_set: The SelectMarkerSet to add
            ignore_markers: SelectMarkerSets which should be ignored because
                they are part of a resolved loop
        """

        for existing_marker_set in self.marker_sets:
            if existing_marker_set.is_subset_eq(marker_set):
                return
        for existing_marker_set in self.marker_sets:
            if marker_set.is_subset_eq(existing_marker_set):
                self.marker_sets.remove(existing_marker_set)
        if marker_set not in self.marker_sets:
            self.marker_sets.append(marker_set)
            self._simplify_if_possible(marker_set, ignore_markers)

    def _simplify_if_possible(
        self,
        causing_marker_set: SelectMarkerSet,
        ignore_markers: Optional[SelectMarkerSetCollection],
    ) -> None:
        """Simplifies the current SelectMarkerSets after a new was added

        Guarantees that no SelectMarkerSet is a subset of an other one.
        Also removes unnecessary markers

        Args:
            causing_marker_set: The SelectMarkerSet which was added and therefore
                caused the simplification
            ignore_markers: SelectMarkerSets which should be ignored because they
                are part of a resolved loop
        """

        possible_merge_sets = [
            marker_set
            for marker_set in self.marker_sets
            if len(marker_set) == len(causing_marker_set)
        ]
        for marker_to_check in causing_marker_set.markers:
            copy_marker_set = copy.copy(causing_marker_set)
            copy_marker_set.markers.remove(marker_to_check)
            merge_marker_sets = []
            for possible_merge_set in possible_merge_sets:
                if possible_merge_set.is_subset_eq(copy_marker_set):
                    for possible_merge_marker in possible_merge_set.markers:
                        if (
                            marker_to_check.adapter.node
                            == possible_merge_marker.adapter.node
                        ):
                            merge_marker_sets.append(possible_merge_set)

            ignore_marker_sets = []
            if ignore_markers is not None:
                possible_ignore_merge_sets = [
                    marker_set
                    for marker_set in ignore_markers.marker_sets
                    if len(marker_set) == len(causing_marker_set)
                ]
                for possible_merge_ignore_set in possible_ignore_merge_sets:
                    if possible_merge_ignore_set.is_subset_eq(copy_marker_set):
                        for (
                            possible_merge_ignore_marker
                        ) in possible_merge_ignore_set.markers:
                            if (
                                marker_to_check.adapter.node
                                == possible_merge_ignore_marker.adapter.node
                            ):
                                if possible_merge_ignore_set not in merge_marker_sets:
                                    ignore_marker_sets.append(possible_merge_ignore_set)

            if len(merge_marker_sets) + len(ignore_marker_sets) == len(
                marker_to_check.adapter.cases
            ):
                for merge_marker_set in merge_marker_sets:
                    self.marker_sets.remove(merge_marker_set)
                self.add_marker_set(copy_marker_set, ignore_markers)

    def has_overlap(self, other: SelectMarkerSetCollection) -> bool:
        """Checks if other has overlap

        Checks if this SelectMarkerSetCollection has any overlap with the provided
        SelectMarkerSetCollection

        Args:
            other: SelectMarkerSetCollection to check for overlap

        Returns:
            True if other has overlap, otherwise False
        """
        for marker_set in other.marker_sets:
            if self.has_overlapping_selection_marker_set(marker_set):
                return True
        return False

    def has_overlapping_selection_marker_set(self, marker_set: SelectMarkerSet) -> bool:
        """Checks if marker_set has overlap with any SelectMarkerSet

        Checks if any of the marker sets in this SelectMarkerSetCollection has overlap with the
        provided marker_set

        Args:
            marker_set: The SelectMarkerSet to check for overlap

        Returns:
            True if it has overlap, otherwise false
        """
        for self_marker_set in self.marker_sets:
            if not self_marker_set.has_conflict(marker_set):
                return True
        return False

    def contains_superset(self, marker_set: SelectMarkerSet) -> bool:
        """Checks if this collections contains a superset of the provided SelectMarkerSet

        Args:
            marker_set: The other SelectMarkerSet to check

        Returns:
            True if this contains a superset of marker_set, otherwise False
        """
        for self_marker_set in self.marker_sets:
            if self_marker_set.is_subset_eq(marker_set):
                return True
        return False

    def intersect(self, other: SelectMarkerSetCollection) -> SelectMarkerSetCollection:
        """Intersects two SelectMarkerSetCollections

        Creates the intersection of two SelectMarkerSetCollections by creating a new
        SelectMarkerSetCollection which contains the intersection of each SelectMarkerSet
        in this collection with each SelectMarkerSet in the other collection.

        Args:
            other: The other SelectMarkerSetCollection to intersect with

        Returns:
            A new SelectMarkerSetCollection with the intersection of this
            and the provided other SelectMarkerSetCollection
        """
        new = SelectMarkerSetCollection()
        for self_marker_set in self.marker_sets:
            for other_marker_set in other.marker_sets:
                result_marker_set = self_marker_set.intersect(other_marker_set)
                if result_marker_set is not None:
                    new.add_marker_set(result_marker_set, None)
        return new

    def __copy__(self) -> SelectMarkerSetCollection:
        copied = SelectMarkerSetCollection()
        copied.marker_sets = [copy.copy(marker_set) for marker_set in self.marker_sets]
        return copied

    def __str__(self):
        return str([str(marker_set) for marker_set in self.marker_sets])

    def __eq__(self, other: Any):
        if type(other) != type(self):
            return False
        elif len(self.marker_sets) != len(other.marker_sets):
            return False
        else:
            for marker_set in self.marker_sets:
                if marker_set not in other.marker_sets:
                    return False
            return True


class SelectMarkerSet:
    """Set of SelectMarkers

    Each type of marker may be added only once
    """

    markers: List[SelectMarker]
    """List of SelectMarkers in this SelectMarkerSet, order has no meaning"""

    def __init__(self):
        """Creates a new SelectMarkerSet with an empty marker list"""

        self.markers = []

    def add_marker(self, marker: SelectMarker) -> None:
        """Adds a marker to the internal marker list

        Asserts that the Adapter of the marker is not known to this SelectMarkerSet

        Args:
            marker: The SelectMarker to add
        """

        for existing_marker in self.markers:
            assert (
                marker.adapter != existing_marker.adapter
            ), "Impossible selection marker"
        if len(marker.adapter.cases) > 1:
            self.markers.append(marker)

    def is_subset_eq(self, other: SelectMarkerSet) -> bool:
        """Checks if the other SelectMarkerSet is a subset of this SelectMarkerSet

        The other set is a subset if each marker in the other set is also in this SelectMarkerSet

        Args:
            other: The other SelectMarkerSet to compare with

        Returns:
            True if other is a subset, otherwise False
        """
        for marker in other.markers:
            if marker not in self.markers:
                return False
        return True

    def intersect(self, other: SelectMarkerSet) -> Optional[SelectMarkerSet]:
        """Intersects two SelectMarkerSets

        Intersects the two SelectMarkerSets by adding all markers from both
        SelectMarkerSets to a new SelectMarkerSet. If an intersection is not possible,
        because both SelectMarkerSets contain different markers from the same node, None
        is returned as the intersection is not possible

        Args:
            other: The other SelectMarkerSet to intersect with

        Returns:
            A new SelectMarkerSet if the intersection is possible, otherwise None
        """

        node_markers: dict[Node, SelectMarker] = {}
        for marker in self.markers:
            node_markers[marker.adapter.node] = marker
        for marker in other.markers:
            if marker.adapter.node in node_markers:
                if node_markers[marker.adapter.node] != marker:
                    return None
            else:
                node_markers[marker.adapter.node] = marker
        select_marker_set = SelectMarkerSet()
        for marker in node_markers.values():
            select_marker_set.add_marker(marker)
        return select_marker_set

    def has_conflict(self, other: SelectMarkerSet) -> bool:
        """Checks if the two SelectMarkerSets have a conflict

        A conflict occurs, if there are SelectMarkers of the same Node
        but different OutputAdapters in the two sets

        Args:
             other: The SelectMarkerSet to compare with

        Returns:
            True if there is a conflict, otherwise False
        """

        return self.intersect(other) is None

    def __copy__(self) -> SelectMarkerSet:
        copied = SelectMarkerSet()
        copied.markers = self.markers.copy()
        return copied

    def __eq__(self, other: Any) -> bool:
        if type(other) != type(self):
            return False
        if len(self.markers) != len(other.markers):
            return False
        else:
            for marker in self.markers:
                if marker not in other.markers:
                    return False
            return True

    def __len__(self) -> int:
        return len(self.markers)

    def __str__(self):
        return str([str(marker) for marker in self.markers])


class SelectMarker:
    """Marker for a Select case"""

    adapter: OutputAdapter
    """The OutputAdapter representing the case"""

    def __init__(self, prop: OutputProperty):
        """Creates a new SelectCase

        Args:
            prop: The property used to create the SelectMarker
        """
        self.adapter = prop.adapter
        assert (
            len(prop.adapter.cases) > 0
        ), "Adapter has no cases, SelectMarker cannot be created"

    @property
    def case(self) -> Optional[str]:
        """The case of the SelectMarker"""

        return self.adapter.case

    def __eq__(self, other: Any):
        if type(other) != type(self):
            return False
        return self.adapter == other.adapter

    def __str__(self):
        return str(self.case)
