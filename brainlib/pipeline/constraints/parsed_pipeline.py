from __future__ import annotations
from typing import List, Dict, Tuple, Optional
from .dynamic_split_marker import *
from .select_marker import *
from .parse_error import *
from .parsed_node import ParsedNode
from collections import deque, Iterable
import typing_utils
from brainlib.pipeline import ConnectionType


class ParsedPipeline:
    """Class representing a parsed pipeline

    Parses the pipeline and checks constraints
    Note that nodes and end_node are only valid if there are no constraint_errors
    """

    nodes: Dict[Node, ParsedNode]
    """All ParsedNodes by the original Node"""
    start_nodes: List[ParsedNode]
    """All start nodes provided in the constructor"""
    config_nodes: List[ParsedNode]
    """All configuration nodes from the meta nodes, provided in the constructor."""
    end_node: Optional[ParsedNode] = None
    """The end node of the pipeline. A end node is defined as node without OutputAdapters"""
    constraint_errors: List[PipelineParseError]
    """A list with all non typing errors"""
    typing_errors: List[PipelineParseError]
    """A list with all typing errors"""

    def __init__(self, start_nodes: List[Node]):
        """Creates a new ParsedPipeline

        Automatically checks the pipeline, found errors are saved in
        constraint_errors and typing_errors

        Args:
            start_nodes: A list with all start nodes in the pipeline graph.
                A start node is defined as node without input adapter. This list has to be compete
        """

        self.nodes = {}
        self.typing_errors = []
        self.constraint_errors = self._parse_pipeline(start_nodes)

    def _parse_pipeline(self, start_nodes: List[Node]) -> List[PipelineParseError]:
        """
        Parses the pipeline
        first finds all nodes and recognizes output_nodes
        then checks select conditions and split markers
        then checks recursions

        Args:
            start_nodes: A list with all start nodes
        """

        if len(start_nodes) == 0:
            return [
                PipelineParseError(
                    PipelineParseErrorType.NO_START_NODES_PROVIDED,
                    "No start nodes provided",
                    PipelinePart(),
                )
            ]

        start_node_errors: List[PipelineParseError] = []
        for start_node in start_nodes:
            if len(start_node.input_adapter) > 0:
                start_node_errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.START_NODE_WITH_INPUT_ADAPTER,
                        "Start node has at least one input adapter",
                        PipelinePart(nodes=[start_node]),
                    )
                )
            start_node_errors += self._find_all_nodes(start_node)

        if len(start_node_errors) > 0:
            return start_node_errors

        self.start_nodes = [self.nodes[start_node] for start_node in start_nodes]
        check_no_missing_nodes_errors = self._check_no_missing_nodes()
        if len(check_no_missing_nodes_errors) > 0:
            return check_no_missing_nodes_errors
        self._check_inputs_are_valid()
        self.typing_errors = self._check_types()
        select_marker_errors = self._check_select_markers()
        if len(select_marker_errors) > 0:
            return select_marker_errors
        split_marker_errors = self._check_split_markers()
        if len(split_marker_errors) > 0:
            return split_marker_errors
        secondary_split_markers = self._check_secondary_split_markers()
        if len(secondary_split_markers) > 0:
            return secondary_split_markers
        valid_end_node_errors = self._check_valid_end_node()
        if len(valid_end_node_errors) > 0:
            return valid_end_node_errors

        return []

    def _find_all_nodes(self, start_node: Node) -> List[PipelineParseError]:
        """Finds all nodes in the subgraph starting with start_node

        Requires that the start_node has no input_adapters
        Creates a ParsedNode foreach node found and adds it to the nodes Dict

        Args:
            start_node: The start node of the
        Returns:
            A list with all errors encoding will traversing the graph
        """

        errors: List[PipelineParseError] = []
        parsed_start_node = ParsedNode(start_node, None)
        node_stack: deque[ParsedNode] = deque([parsed_start_node])
        self.nodes[start_node] = parsed_start_node
        errors += self._find_nodes_recursive(node_stack)
        if self.end_node is None:
            errors.append(
                PipelineParseError(
                    PipelineParseErrorType.NO_END_NODE,
                    "No end node found from start node. This may indicate that the pipeline is not a connected graph",
                    PipelinePart(nodes=[start_node]),
                )
            )
        return errors

    def _find_nodes_recursive(
        self, node_stack: deque[ParsedNode]
    ) -> List[PipelineParseError]:
        """Finds all nodes in the graph recursively

        Args:
            node_stack: The current path in the graph which was already traversed
        Returns:
            A list with all encountered errors
        """

        errors = []
        current_node: ParsedNode = node_stack[-1]
        if not self._has_output_connections(current_node.node):
            if self.end_node is not None and self.end_node != current_node:
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.MULTIPLE_END_NODES,
                        "Two or more end nodes found",
                        PipelinePart(nodes=[current_node.node]),
                    )
                )
            else:
                self.end_node = current_node

        for output_adapter in current_node.node.output_adapter.values():
            for connection in output_adapter.connections:
                foreign_input_adapter: InputAdapter = connection.input_property.adapter
                if foreign_input_adapter.node not in self.nodes:
                    new_node = ParsedNode(
                        foreign_input_adapter.node, foreign_input_adapter
                    )
                    self.nodes[foreign_input_adapter.node] = new_node
                    node_stack.append(new_node)
                    errors += self._find_nodes_recursive(node_stack)
                    node_stack.pop()

        return errors

    def _check_no_missing_nodes(self) -> List[PipelineParseError]:
        """Checks that no missing nodes exist in the graph

        A missing node is a node, that is connected to the graph, but not reachable via the
        start nodes (e.g. a not included start node)

        Returns:
            A list with all found errors
        """

        errors: List[PipelineParseError] = []
        found_nodes: set[Node] = set()
        nodes_to_check: deque[Node] = deque(
            [parsed_node.node for parsed_node in self.start_nodes]
        )
        while len(nodes_to_check) > 0:
            node = nodes_to_check.pop()
            if node not in self.nodes:
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.UNREACHABLE_NODE_FROM_START_NODES,
                        "Found node which is not reachable from start nodes",
                        PipelinePart(nodes=[node]),
                    )
                )
            found_nodes.add(node)
            for input_adapter in node.input_adapter:
                for connection in input_adapter.connections:
                    connected_node = connection.output_property.adapter.node
                    if connected_node not in found_nodes:
                        nodes_to_check.append(connected_node)
        return errors

    def _check_types(self) -> List[PipelineParseError]:
        """Checks that all types are compatible

        Especially checks that the result of a merge is a list, and that there is
        an Iterable before a split

        Returns:
            All found type errors
        """

        errors: List[PipelineParseError] = []
        for node in self.nodes.values():
            for output_adapter in node.node.output_adapter.values():
                for connection in output_adapter.connections:
                    if connection.connection_type == ConnectionType.NO_SPLIT:
                        if not typing_utils.issubtype(
                            connection.output_property.var_type,
                            connection.input_property.var_type,
                        ):
                            errors.append(
                                PipelineParseError(
                                    PipelineParseErrorType.CONNECTION_TYPE_CONFLICT,
                                    "Output type is not a subtype of input type",
                                    PipelinePart(connections=[connection]),
                                )
                            )
                    elif connection.connection_type == ConnectionType.SPLIT:
                        if not typing_utils.issubtype(
                            connection.output_property.var_type,
                            Iterable[connection.input_property.var_type],
                        ):
                            errors.append(
                                PipelineParseError(
                                    PipelineParseErrorType.SPLIT_CONNECTION_TYPE_CONFLICT,
                                    "Output type is not a subtype of Iterable[input type]",
                                    PipelinePart(connections=[connection]),
                                )
                            )
                    else:
                        if not typing_utils.issubtype(
                            List[connection.output_property.var_type],
                            connection.input_property.var_type,
                        ):
                            errors.append(
                                PipelineParseError(
                                    PipelineParseErrorType.MERGE_CONNECTION_TYPE_CONFLICT,
                                    "Input type is not compatible with List[output type]",
                                    PipelinePart(connections=[connection]),
                                )
                            )
        return errors

    def _check_inputs_are_valid(self) -> List[PipelineParseError]:
        """Checks that all inputs of nodes are valid

        Checks that all input properties of all input adapters
        (including secondary!) have at least one ingoing connection
        Also checks that all input adapters have the same properties

        Returns:
            A list with all found errors
        """

        errors: List[PipelineParseError] = []
        for node in self.nodes.values():
            properties: Optional[set[InputProperty]] = None
            for input_adapter in node.node.input_adapter:
                adapter_properties = {
                    prop for prop in input_adapter.properties.values()
                }
                if properties is None:
                    properties = adapter_properties
                elif properties != adapter_properties:
                    errors.append(
                        PipelineParseError(
                            PipelineParseErrorType.INCOMPATIBLE_INPUT_PROPERTIES,
                            "Properties of different input adapters of the same node are incompatible",
                            PipelinePart(input_adapters=[input_adapter]),
                        )
                    )

                connection_properties = {
                    connection.input_property
                    for connection in input_adapter.connections
                }
                if (
                    properties == adapter_properties
                    and properties != connection_properties
                ):
                    errors.append(
                        PipelineParseError(
                            PipelineParseErrorType.MISSING_INGOING_CONNECTIONS,
                            "At least one input property on at least one input adapter has no connections",
                            PipelinePart(
                                input_properties=list(
                                    properties.difference(connection_properties)
                                )
                            ),
                        )
                    )
        return errors

    def _check_select_markers(self) -> List[PipelineParseError]:
        """Checks the select markers, including loops

        Returns:
            A list with all found errors
        """

        errors: List[PipelineParseError] = []
        has_updates: bool = True
        select_split_state_backup = {
            node.node: copy.copy(node.select_split_state)
            for node in self.nodes.values()
        }
        counter = 0
        while has_updates:
            counter += 1
            self._clear_select_markers()
            errors = self._update_select_markers()
            self._reset_ignore_markers()
            errors += self._update_cyclic_select_markers()

            new_select_split_state_backup = {
                node.node: copy.copy(node.select_split_state)
                for node in self.nodes.values()
            }
            has_updates = select_split_state_backup != new_select_split_state_backup
            select_split_state_backup = new_select_split_state_backup

        return errors

    def _clear_select_markers(self) -> None:
        """Removes all select markers

        Removes all select markers and therefore resets
        that part of the pipeline evaluation
        """

        for node in self.nodes.values():
            node.select_split_state.select_marker_set_collection = None

    def _reset_ignore_markers(self) -> None:
        """Removes all ignore markers

        Removes all ignore markers and therefore
        resets that part of the pipeline evaluation
        """

        for node in self.nodes.values():
            node.select_split_state.ignore_marker_set_collection = (
                SelectMarkerSetCollection()
            )

    def _update_select_markers(self) -> List[PipelineParseError]:
        """Updates the non-cyclic select markers


        Searches for non-recursive select markers and updates all
        nodes based on the results

        Returns:
            A list with all found errors
        """

        has_updates: bool = True
        errors: List[PipelineParseError] = []

        while has_updates:
            has_updates = False
            errors = []
            for node in self.nodes.values():
                result = self._update_node_select_markers(node)
                errors += result.errors
                has_updates |= result.has_updates

        return errors

    def _calc_input_adapter_selection_marker_set_collection(
        self,
        input_adapter: InputAdapter,
        ignore_markers: Optional[SelectMarkerSetCollection],
    ) -> Tuple[Optional[SelectMarkerSetCollection], List[PipelineParseError]]:
        """Calculates the SelectionMarkerSetCollection of an InputAdapter

        the first value is only returned if no conflict occurred
        the UpdateResult is only returned, if a conflict occurred

        Args:
            input_adapter: The InputAdapter to calculate the SelectionMarkerSetCollection for
            ignore_markers: SelectMarkers which are ignored because they are resolved due to a loop

        Returns:
            The calculated SelectMarkerSetCollection for the adapter and a list of errors
        """

        for connection in input_adapter.connections:
            if (
                self.nodes[
                    connection.output_property.adapter.node
                ].select_split_state.select_marker_set_collection
                is None
            ):
                return None, []

        property_smscs: Dict[InputProperty, SelectMarkerSetCollection] = {}
        for input_property in input_adapter.properties.values():
            property_connections = [
                connection
                for connection in input_adapter.connections
                if connection.input_property == input_property
            ]
            new_property_smsc = SelectMarkerSetCollection()
            for connection in property_connections:
                input_smsc = copy.copy(
                    self.nodes[
                        connection.output_property.adapter.node
                    ].select_split_state.select_marker_set_collection
                )
                for input_sms in input_smsc.marker_sets:
                    input_sms.add_marker(SelectMarker(connection.output_property))
                    if new_property_smsc.has_overlapping_selection_marker_set(
                        input_sms
                    ):
                        return None, [
                            PipelineParseError(
                                PipelineParseErrorType.CONFLICTING_SELECT_MARKERS,
                                "Multiple inputs for same input properties may be available simultaneously",
                                PipelinePart(
                                    input_properties=[input_property],
                                    connections=[connection],
                                ),
                            )
                        ]
                    else:
                        new_property_smsc.add_marker_set(input_sms, ignore_markers)

            property_smscs[input_property] = new_property_smsc

        property_select_marker_set_collections = list(property_smscs.values())
        result_smsc = property_select_marker_set_collections.pop()
        for prop_smsc in property_select_marker_set_collections:
            result_smsc = result_smsc.intersect(prop_smsc)

        if len(result_smsc.marker_sets) == 0:
            return None, [
                PipelineParseError(
                    PipelineParseErrorType.UNREACHABLE_NODE,
                    "InputAdapter of the node cannot be reached, mutually exclusive conditions for properties",
                    PipelinePart(input_adapters=[input_adapter]),
                )
            ]
        return result_smsc, []

    def _update_node_select_markers(self, node: ParsedNode) -> _UpdateResult:
        """Updates the selection markers of a node based on the connections to its primary input adapter

        Args:
            node: The node for which to update the SelectMarkers

        Returns:
            An UpdateResult containing both if updates occurred and a list of errors
        """

        if node.select_split_state.select_marker_set_collection is not None:
            return _UpdateResult(has_updates=False)
        if node.primary_input_adapter is not None:

            (
                node_smsc,
                errors,
            ) = self._calc_input_adapter_selection_marker_set_collection(
                node.primary_input_adapter,
                node.select_split_state.ignore_marker_set_collection,
            )
            if node_smsc is not None:
                node.select_split_state.select_marker_set_collection = node_smsc
            else:
                return _UpdateResult(False, errors)

        else:
            node.select_split_state.select_marker_set_collection = (
                SelectMarkerSetCollection()
            )
            node.select_split_state.select_marker_set_collection.add_marker_set(
                SelectMarkerSet(), None
            )

        return _UpdateResult(has_updates=True)

    def _update_cyclic_select_markers(self) -> List[PipelineParseError]:
        """Updates the select markers based on loops

        Searches for recursive select markers and updates all
        nodes based on the results, including ignore markers

        Returns:
            A list with all found errors
        """

        errors: List[PipelineParseError] = []

        for node in self.nodes.values():
            errors += self._update_node_cyclic_select_markers(node)

        return errors

    def _update_node_cyclic_select_markers(
        self, node: ParsedNode
    ) -> List[PipelineParseError]:
        """Updates the select markers and ignore markers of a cyclic node

        Args:
            node: Updates the cyclic SelectMarkers for a specific node

        Returns:
            A list with all found errors
        """

        secondary_input_adapters = [
            input_adapter
            for input_adapter in node.node.input_adapter
            if input_adapter != node.primary_input_adapter
        ]
        if len(secondary_input_adapters) == 0:
            return []
        adapter_smscs: Dict[InputAdapter, SelectMarkerSetCollection] = {}
        for input_adapter in secondary_input_adapters:
            (
                adapter_marker_collection,
                errors,
            ) = self._calc_input_adapter_selection_marker_set_collection(
                input_adapter, None
            )
            if adapter_marker_collection is None:
                return errors
            adapter_smscs[input_adapter] = adapter_marker_collection

        combined_smsc = SelectMarkerSetCollection()
        for adapter_smsc in adapter_smscs.values():
            for marker_set in adapter_smsc.marker_sets:
                combined_smsc.add_marker_set(marker_set, None)

        errors: List[PipelineParseError] = []

        for marker_set in combined_smsc.marker_sets:
            if (
                marker_set
                in node.select_split_state.select_marker_set_collection.marker_sets
            ):
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.MISSING_CYCLE_CONDITION,
                        "A cycle is missing a cycle condition, it cannot be guaranteed that the loop can be exited",
                        PipelinePart(),
                    )
                )

        for adapter_1 in adapter_smscs:
            for adapter_2 in adapter_smscs:
                if adapter_1 != adapter_2:
                    adapter_smsc_1 = adapter_smscs[adapter_1]
                    adapter_smsc_2 = adapter_smscs[adapter_2]
                    if adapter_smsc_1.has_overlap(adapter_smsc_2):
                        errors.append(
                            PipelineParseError(
                                PipelineParseErrorType.MULTIPLE_LOOPS,
                                "Different secondary input adapters overlap in input",
                                PipelinePart(input_adapters=[adapter_1, adapter_2]),
                            )
                        )

        for constraint_sms in combined_smsc.marker_sets:
            node_constraints, loop_constraints = self._get_loop_constraints(
                node, constraint_sms
            )
            (
                _,
                ignore_constraints_errors,
            ) = self._update_ignore_constraints_and_check_no_leak(
                node, node_constraints, loop_constraints, set(), node.node
            )
            errors += ignore_constraints_errors

        return errors

    def _update_ignore_constraints_and_check_no_leak(
        self,
        start_node: ParsedNode,
        current_ignore_sms: SelectMarkerSet,
        remaining_loop_constraints: SelectMarkerSet,
        already_visited: set[Node],
        target_node: Node,
    ) -> Tuple[set[Node], List[PipelineParseError]]:
        """
        Traverses the pipeline and updates the ignore_select_marker_set_collections
        current_ignore_sms is the SelectMarkerSet with should be added to all found nodes
        if any node important for remaining_loop_constraints is found, a recursive call with an updated
        current_ignore_sms should be made
        returned are all nodes, which are already updated, to reduce the unnecessary complexity of the function

        Args:
            start_node: The node from which on ignore constraints are set
            current_ignore_sms: The ignore constraints which are applied to the current node
            remaining_loop_constraints: Splits which are to be found in the pipeline
            target_node: The node causing the loop which should be found

        Returns:
            A set with found nodes and a list with errors
        """

        constrain_by_nodes: Dict[Node, SelectMarker] = {
            marker.adapter.node: marker for marker in remaining_loop_constraints.markers
        }
        found_nodes: set[Node] = already_visited
        nodes_to_check: deque[ParsedNode] = deque([start_node])
        while len(nodes_to_check) > 0:
            node_to_update = nodes_to_check.pop()
            if node_to_update.node not in found_nodes:
                if node_to_update.node in constrain_by_nodes:
                    new_constraint = constrain_by_nodes[node_to_update.node]
                    copy_current_ignore_sms = copy.copy(current_ignore_sms)
                    copy_current_ignore_sms.add_marker(new_constraint)
                    copy_remaining_loop_constraints = copy.copy(
                        remaining_loop_constraints
                    )
                    copy_remaining_loop_constraints.markers.remove(new_constraint)
                    (
                        already_found_nodes,
                        errors,
                    ) = self._update_ignore_constraints_and_check_no_leak(
                        node_to_update,
                        copy_current_ignore_sms,
                        copy_remaining_loop_constraints,
                        found_nodes.copy(),
                        target_node,
                    )
                    found_nodes = found_nodes.union(already_found_nodes)
                    if len(errors) > 0:
                        return set(), errors
                    if len(copy_remaining_loop_constraints.markers) == 0:
                        errors = self._check_no_leak(
                            new_constraint.adapter, target_node
                        )
                        if len(errors) > 0:
                            return set(), errors
                else:
                    found_nodes.add(node_to_update.node)
                    if len(current_ignore_sms.markers) > 0:
                        node_to_update.select_split_state.ignore_marker_set_collection.add_marker_set(
                            current_ignore_sms, None
                        )
                    for output_adapter in node_to_update.node.output_adapter.values():
                        if output_adapter is not None:
                            for connection in output_adapter.connections:
                                nodes_to_check.append(
                                    self.nodes[connection.input_property.adapter.node]
                                )
        return found_nodes, []

    def _check_no_leak(
        self, start_adapter: OutputAdapter, target_node: Node
    ) -> List[PipelineParseError]:
        """Checks that a loop does not leak

        Checks that only one loop occurs, aka that only the secondary input adapter of the target node is reached
        it is ok if a secondary input adapter is reached, if the primary input adapter was found before

        Args:
            start_adapter: The OutputAdapter from which to to start on leak checking
            target_node: The node which resolves the loop

        Returns:
            A list with all found errors
        """
        found_nodes: set[Node] = {target_node}
        nodes_to_check: deque[Node] = deque(
            [
                connection.input_property.adapter.node
                for connection in start_adapter.connections
            ]
        )

        while len(nodes_to_check) > 0:
            node_to_check = nodes_to_check.pop()
            if node_to_check not in found_nodes:
                for output_adapter in node_to_check.output_adapter.values():
                    for connection in output_adapter.connections:
                        connected_adapter = connection.input_property.adapter
                        connected_node = connected_adapter.node
                        if connected_node not in found_nodes:
                            if (
                                self.nodes[connected_node].primary_input_adapter
                                != connected_adapter
                            ):
                                return [
                                    PipelineParseError(
                                        PipelineParseErrorType.MULTIPLE_LOOPS,
                                        "Found multiple secondary input adapter in loop",
                                        PipelinePart(
                                            input_adapters=[connected_adapter],
                                            nodes=[target_node],
                                        ),
                                    )
                                ]
                            else:
                                nodes_to_check.append(connected_node)
        return []

    @staticmethod
    def _get_loop_constraints(
        node: ParsedNode, adapter_sms: SelectMarkerSet
    ) -> Tuple[SelectMarkerSet, SelectMarkerSet]:
        """Gets the loop constraints for a node

        Gets the loop constraints based on a node and an input SelectMarkerSet
        Returns the node SelectMarkerSet and a new SelectMarkerSet with the loop constraints

        Args:
            node: The node for which to get the loop constraints

        Returns:
            Returns the loop constraints for a specific node
        """
        node_smsc = node.select_split_state.select_marker_set_collection
        for node_sms in node_smsc.marker_sets:
            if adapter_sms.is_subset_eq(node_sms):
                adapter_copy_sms = copy.copy(adapter_sms)
                for marker in node_sms.markers:
                    if marker in adapter_copy_sms.markers:
                        adapter_copy_sms.markers.remove(marker)
                return node_sms, adapter_copy_sms
        raise Exception("Could not find necessary node SelectMarkerSet")

    def _check_split_markers(self) -> List[PipelineParseError]:
        """Checks that all split markers are valid

        Checks that only one property has a split or merge marker, and that all connections
        to that property have the same split or merge marker
        does not check that all these markers are associated with the same property

        Returns:
            A list with all found errors
        """
        errors: List[PipelineParseError] = []
        for node in self.nodes.values():
            sm_input_property: Optional[InputProperty] = None
            if node.primary_input_adapter is not None:
                for connection in node.primary_input_adapter.connections:
                    if connection.connection_type != ConnectionType.NO_SPLIT:
                        if (
                            sm_input_property is not None
                            and sm_input_property != connection.input_property
                        ):
                            errors.append(
                                PipelineParseError(
                                    PipelineParseErrorType.TOO_MANY_SPLIT_MARKERS,
                                    "Found more than one input property with split or merge markers",
                                    PipelinePart(
                                        input_properties=[
                                            sm_input_property,
                                            connection.input_property,
                                        ]
                                    ),
                                )
                            )
        if len(errors) > 0:
            return errors
        return self._update_split_markers()

    def _update_split_markers(self) -> List[PipelineParseError]:
        """Updates DynamicSplitMarkerStack while possible

        Updates the split markers for all nodes including
        loops.

        Returns:
            A list with all found errors
        """
        errors: List[PipelineParseError] = []
        has_updates = True
        while has_updates:
            errors = []
            has_updates = False
            for node in self.nodes.values():
                result = self._update_node_split_markers(node)
                has_updates |= result.has_updates
                errors += result.errors

        return errors

    def _check_select_marker_for_merge_marker(
        self, connection: Connection, merge_marker: DynamicSplitMarker
    ) -> List[PipelineParseError]:
        """Checks that the select marker is correct for a merge marker

        Checks that the select markers at split are that same as at merge

        Args:
            connection: The merge Connection to check
            merge_marker: The MergeMarker to check

        Returns:
            A list with all found errors
        """
        merge_smsc = copy.copy(
            self.nodes[
                connection.output_property.adapter.node
            ].select_split_state.select_marker_set_collection
        )
        for sms in merge_smsc.marker_sets:
            sms.add_marker(SelectMarker(connection.output_property))
        split_smsc = copy.copy(
            self.nodes[
                merge_marker.adapter.node
            ].select_split_state.select_marker_set_collection
        )
        for sms in split_smsc.marker_sets:
            sms.add_marker(SelectMarker(merge_marker.prop))

        if merge_smsc != split_smsc:
            return [
                PipelineParseError(
                    PipelineParseErrorType.MERGE_MARKER_SELECT_CONFLICT,
                    "Merge has other conditions than split",
                    PipelinePart(connections=[connection]),
                )
            ]
        else:
            return []

    def _calc_input_adapter_dynamic_split_marker_stack(
        self, input_adapter: InputAdapter
    ) -> Tuple[
        Optional[
            Tuple[DynamicSplitMarkerStack, Dict[Optional[str], DynamicSplitMarkerStack]]
        ],
        List[PipelineParseError],
    ]:
        """Calculates the DynamicSplitMarkerStack for a specific InputAdapter

        The first value is only returned if no conflict occurred,
        the UpdateResult is only returned, if a conflict occurred

        Args:
            input_adapter: The InputAdapter to calculate the DynamicSplitMarkerStack for

        Returns:
            DynamicSplitMarkerStack for the InputAdapter and all properties of the input adapter,
            and all errors occurred
        """
        property_dynamic_split_marker_stacks: Dict[
            Optional[str], DynamicSplitMarkerStack
        ] = {}
        for connection in input_adapter.connections:
            if (
                self.nodes[
                    connection.output_property.adapter.node
                ].select_split_state.dynamic_split_marker_stack
                is None
            ):
                return None, []

        errors: List[PipelineParseError] = []

        for input_property in input_adapter.properties.values():
            property_connections = [
                connection
                for connection in input_adapter.connections
                if connection.input_property == input_property
            ]
            dsms: Optional[DynamicSplitMarkerStack] = None
            for connection in property_connections:
                connection_dsms_copy = copy.copy(
                    self.nodes[
                        connection.output_property.adapter.node
                    ].select_split_state.dynamic_split_marker_stack
                )

                if connection.connection_type == ConnectionType.SPLIT:
                    connection_dsms_copy.markers.append(
                        DynamicSplitMarker(connection.output_property)
                    )
                elif connection.connection_type == ConnectionType.MERGE:
                    if len(connection_dsms_copy.markers) == 0:
                        errors.append(
                            PipelineParseError(
                                PipelineParseErrorType.CONFLICTING_SPLIT_MARKERS,
                                "Merge without spit found",
                                PipelinePart(connections=[connection]),
                            )
                        )
                    else:
                        merge_marker = connection_dsms_copy.markers.pop()
                        errors += self._check_select_marker_for_merge_marker(
                            connection, merge_marker
                        )

                if dsms is None:
                    dsms = connection_dsms_copy
                elif dsms != connection_dsms_copy:
                    errors.append(
                        PipelineParseError(
                            PipelineParseErrorType.CONFLICTING_SPLIT_MARKERS,
                            "Different ingoing connections have different split states",
                            PipelinePart(input_adapters=[input_adapter]),
                        )
                    )

            property_dynamic_split_marker_stacks[input_property.identifier] = dsms

        if len(errors) > 0:
            return None, errors

        super_stack: Optional[DynamicSplitMarkerStack] = None
        for property_dsms in property_dynamic_split_marker_stacks.values():
            if super_stack is None:
                super_stack = property_dsms
            elif super_stack.is_sub(property_dsms):
                pass
            elif property_dsms.is_sub(super_stack):
                super_stack = property_dsms
            else:
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.CONFLICTING_SPLIT_MARKERS,
                        "Different input properties have conflicting split state",
                        PipelinePart(nodes=[input_adapter.node]),
                    )
                )

        if len(errors) > 0:
            return None, errors

        return (copy.copy(super_stack), property_dynamic_split_marker_stacks), []

    def _update_node_split_markers(self, node: ParsedNode) -> _UpdateResult:
        """Updates the DynamicSplitMarkerStack for a node

        Args:
            node: The node for which to update the DynamicSplitMarkerStack

        Returns:
            A list with all found errors and if updates occurred
        """

        if node.select_split_state.dynamic_split_marker_stack is not None:
            return _UpdateResult(False)

        if (
            node.primary_input_adapter is not None
            and len(node.primary_input_adapter.properties) > 0
        ):
            result, errors = self._calc_input_adapter_dynamic_split_marker_stack(
                node.primary_input_adapter
            )
            if result is None:
                return _UpdateResult(False, errors)
            else:
                adapter_dsms, _ = result
                node.select_split_state.dynamic_split_marker_stack = adapter_dsms
        else:
            node.select_split_state.dynamic_split_marker_stack = (
                DynamicSplitMarkerStack()
            )

        return _UpdateResult(True)

    def _check_secondary_split_markers(self) -> List[PipelineParseError]:
        """Checks that the split markers on the secondary

        Input adapters match the markers on the primary
        input adapters

        Returns:
            A list with all found errors
        """
        errors: List[PipelineParseError] = []
        for node in self.nodes.values():
            if node.primary_input_adapter is not None:
                (
                    primary_result,
                    primary_errors,
                ) = self._calc_input_adapter_dynamic_split_marker_stack(
                    node.primary_input_adapter
                )
                errors += primary_errors
                if primary_result is not None:
                    primary_adapter_dsms, primary_property_dsms = primary_result
                    primary_property_name_dsms = {
                        prop: primary_property_dsms[prop]
                        for prop in primary_property_dsms
                    }
                    for input_adapter in node.node.input_adapter:
                        if input_adapter != node.primary_input_adapter:
                            (
                                secondary_result,
                                secondary_errors,
                            ) = self._calc_input_adapter_dynamic_split_marker_stack(
                                input_adapter
                            )
                            errors += secondary_errors
                            if secondary_result is not None:
                                (
                                    secondary_adapter_dsms,
                                    secondary_property_dsms,
                                ) = secondary_result
                                for prop in secondary_property_dsms:
                                    if (
                                        secondary_property_dsms[prop]
                                        != primary_property_name_dsms[prop]
                                    ):
                                        errors.append(
                                            PipelineParseError(
                                                PipelineParseErrorType.SECONDARY_INPUT_ADAPTER_CONFLICT,
                                                "Input adapters of node have different split state",
                                                PipelinePart(
                                                    input_adapters=[
                                                        node.primary_input_adapter,
                                                        input_adapter,
                                                    ]
                                                ),
                                            )
                                        )
        return errors

    def _check_valid_end_node(self) -> List[PipelineParseError]:
        """Checks that the recognized end node has no split or select markers

        Returns:
            A list with all found errors
        """
        if (
            len(
                self.end_node.select_split_state.select_marker_set_collection.marker_sets
            )
            == 0
        ):
            return [
                PipelineParseError(
                    PipelineParseErrorType.INVALID_END_NODE,
                    "End node is not reachable",
                    PipelinePart(nodes=[self.end_node.node]),
                )
            ]
        elif (
            len(
                self.end_node.select_split_state.select_marker_set_collection.marker_sets
            )
            > 1
            or len(
                self.end_node.select_split_state.select_marker_set_collection.marker_sets[
                    0
                ].markers
            )
            != 0
        ):
            return [
                PipelineParseError(
                    PipelineParseErrorType.INVALID_END_NODE,
                    "End node cannot be reached in any case",
                    PipelinePart(nodes=[self.end_node.node]),
                )
            ]
        elif (
            len(self.end_node.select_split_state.dynamic_split_marker_stack.markers) > 0
        ):
            return [
                PipelineParseError(
                    PipelineParseErrorType.INVALID_END_NODE,
                    "End nodes has split state",
                    PipelinePart(nodes=[self.end_node.node]),
                )
            ]
        else:
            return []

    @staticmethod
    def _has_output_connections(node: Node) -> bool:
        """ "Checks if a node has outgoing connections

        Args:
            node: The Node to check for outgoing connections

        Returns:
            True if any OutputAdapter of the provided node has connections
        """
        for output_adapter in node.output_adapter.values():
            if len(output_adapter.connections) > 0:
                return True
        return False


class _UpdateResult:

    has_updates: bool
    """True if updates occurred"""
    errors: List[PipelineParseError]
    """A list of errors"""

    def __init__(
        self,
        has_updates: bool = False,
        errors: Optional[List[PipelineParseError]] = None,
    ):
        self.has_updates = has_updates
        self.errors = errors or []

    @property
    def has_errors(self):
        """True if there are errors"""
        return len(self.errors) > 0
