from __future__ import annotations
from typing import List, Dict, Tuple, Optional, Set, Iterable
from .dynamic_split_marker import DynamicSplitMarkerStack, DynamicSplitMarker
from .select_marker import SelectMarker, SelectMarkerSetCollection, SelectMarkerSet
from .parse_error import PipelineParseError, PipelinePart, PipelineParseErrorType
from .parsed_node import ParsedNode
from collections import deque
import typing_utils
from brainlib.pipeline import (
    ConnectionType,
    Node,
    MetaPipeline,
    MetaNode,
    InputAdapter,
    InputProperty,
    Connection,
)
import copy


class ParsedPipeline:
    """Class representing a parsed pipeline
    Parses the pipeline and checks constraints
    Note that nodes and start_node are only valid if there are no constraint_errors
    """

    nodes: Dict[Node, ParsedNode]
    """All ParsedNodes by the original Node"""
    start_nodes: List[ParsedNode]
    """All start nodes provided in the constructor"""
    constraint_errors: List[PipelineParseError]
    """A list with all non typing errors"""
    typing_errors: List[PipelineParseError]
    """A list with all typing errors"""

    def __init__(self, pipeline: MetaPipeline):
        """Creates a new ParsedPipeline
        Automatically checks the pipeline, found errors are saved in
        constraint_errors and typing_errors
        Args:
            pipeline:
        """

        self.nodes = {}
        self.typing_errors = []
        self.start_nodes = []
        self.constraint_errors = self._parse_pipeline(pipeline)

    def _parse_pipeline(self, pipeline: MetaPipeline) -> List[PipelineParseError]:
        """
        Parses the pipeline
        first finds all nodes and recognizes output_nodes
        then checks select conditions and split markers
        then checks recursions
        Args:
            pipeline: The MetaPipeline to parse
        """

        meta_pipeline_errors: List[PipelineParseError] = self._find_all_nodes(pipeline)
        if len(meta_pipeline_errors) > 0:
            return meta_pipeline_errors
        input_errors = self._check_inputs_are_valid()
        if len(input_errors) > 0:
            return input_errors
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
        meta_node_end_node_errors = self._check_meta_node_end_nodes(pipeline)
        return meta_node_end_node_errors

    def _find_all_nodes(self, pipeline: MetaPipeline) -> List[PipelineParseError]:
        """Finds all nodes in the subgraph starting with start_node
        Requires that the start_node has no input_adapters
        Creates a ParsedNode foreach node found and adds it to the nodes Dict
        Args:
            pipeline: The MetaPipeline to parse
        Returns:
            A list with all errors encoding will traversing the graph
        """

        errors: List[PipelineParseError] = []
        begin_nodes = [meta_node.begin_node for meta_node in pipeline.meta_nodes]
        for meta_node in pipeline.meta_nodes:
            errors += self._check_meta_node(meta_node, begin_nodes)

        if len(errors) > 0:
            return errors

        for meta_node in pipeline.meta_nodes:
            errors = self._find_all_nodes_internal(meta_node)
            if len(errors) > 0:
                return errors
        return self._check_no_missing_nodes(pipeline)

    def _check_no_missing_nodes(
        self, pipeline: MetaPipeline
    ) -> List[PipelineParseError]:
        """Checks that there are no nodes part of no MetaNode

        Args:
            pipeline: The MetaPipeline containing all MetaNodes to check

        Returns:
            A list with all found errors
        """

        errors: List[PipelineParseError] = []
        for meta_node in pipeline.meta_nodes:
            begin_node = meta_node.begin_node
            for input_adapter in begin_node.input_adapters:
                for connection in input_adapter.connections:
                    input_node = connection.output_property.adapter.node
                    if input_node not in self.nodes:
                        errors.append(
                            PipelineParseError(
                                PipelineParseErrorType.UNKNOWN_NODE,
                                "Node is not part of any MetaNode",
                                PipelinePart(nodes=[input_node]),
                            )
                        )
                    elif self.nodes[input_node].meta_node == meta_node:
                        errors.append(
                            PipelineParseError(
                                PipelineParseErrorType.INVALID_BEGIN_NODE,
                                "The beginNode of a MetaNode is not valid because an input is"
                                + "connected to another Node from the same MetaNode",
                                PipelinePart(nodes=[begin_node, input_node]),
                            )
                        )
        return errors

    @staticmethod
    def _check_meta_node(
        meta_node: MetaNode, begin_nodes: List[Node]
    ) -> List[PipelineParseError]:
        """Checks the beginNode, endNode and all connections
        Checks that the beginNode has no secondary InputAdapters.
        Checks that the endNode has only one case.
        Checks that all connections from the endNode have no split or merge marker
        Checks that all endNodes are only connected to other beginNodes
        Args:
            meta_node: The MetaNode to check
            begin_nodes: All beginNodes of the MetaPipeline
        Returns:
            A list of al encountered errors
        """

        errors: List[PipelineParseError] = []

        if len(meta_node.begin_node.input_adapters) > 1:
            errors.append(
                PipelineParseError(
                    PipelineParseErrorType.META_NODE_BEGIN_NODE_SECONDARY_INPUT_ADAPTERS,
                    "MetaNode beginNode has secondary InputAdapters",
                    PipelinePart(nodes=[meta_node.begin_node]),
                )
            )
        if len(meta_node.end_node.output_adapters) > 1:
            errors.append(
                PipelineParseError(
                    PipelineParseErrorType.META_NODE_END_NODE_TOO_MANY_CASES,
                    "MetaNode endNode has too many OutputAdapters",
                    PipelinePart(nodes=[meta_node.end_node]),
                )
            )
        if len(meta_node.end_node.output_adapters) > 0:
            for connection in meta_node.end_node.output_adapters[None].connections:
                if connection.connection_type != ConnectionType.NO_SPLIT:
                    errors.append(
                        PipelineParseError(
                            PipelineParseErrorType.INVALID_META_NODE_CONNECTION,
                            "Connection between MetaNodes has split or merge marker",
                            PipelinePart(connections=[connection]),
                        )
                    )
                if connection.input_property.adapter.node not in begin_nodes:
                    errors.append(
                        PipelineParseError(
                            PipelineParseErrorType.META_NODE_LEAK,
                            "Invalid connection from the endNode of a MataNode to a non-beginNode",
                            PipelinePart(connections=[connection]),
                        )
                    )
        return errors

    def _find_all_nodes_internal(self, meta_node: MetaNode) -> List[PipelineParseError]:
        """Finds all nodes in the subgraph recursively
        Creates ParsedNodes, and adds start and end nodes
        Args:
            meta_node: the MetaNode to check
        Returns:
            A list with all encountered errors
        """

        start_nodes = self._find_meta_node_start_nodes(meta_node)
        for start_node in start_nodes:
            if start_node in self.nodes:
                return [
                    PipelineParseError(
                        PipelineParseErrorType.META_NODE_LEAK,
                        "Meta node has a leak with unknown origin",
                        PipelinePart(nodes=[meta_node.begin_node]),
                    )
                ]
            else:
                parsed_start_node = ParsedNode(start_node, meta_node, None)
                self.nodes[start_node] = parsed_start_node
                self.start_nodes.append(parsed_start_node)

        if meta_node.begin_node not in self.nodes:
            parsed_begin_node = ParsedNode(
                meta_node.begin_node, meta_node, meta_node.begin_node.input_adapters[0]
            )
            self.nodes[meta_node.begin_node] = parsed_begin_node

        errors: List[PipelineParseError] = []
        nodes_to_check: deque[Node] = deque(start_nodes + [meta_node.begin_node])
        while len(nodes_to_check) > 0:
            current_node = self.nodes[nodes_to_check.pop()]
            if current_node.node != meta_node.end_node:
                for output_adapter in current_node.node.output_adapters.values():
                    for connection in output_adapter.connections:
                        foreign_input_adapter: InputAdapter = (
                            connection.input_property.adapter
                        )
                        if foreign_input_adapter.node not in self.nodes:
                            new_node = ParsedNode(
                                foreign_input_adapter.node,
                                meta_node,
                                foreign_input_adapter,
                            )
                            self.nodes[foreign_input_adapter.node] = new_node
                            nodes_to_check.append(new_node.node)
                        elif (
                            self.nodes[foreign_input_adapter.node].meta_node
                            != meta_node
                        ):
                            errors.append(
                                PipelineParseError(
                                    PipelineParseErrorType.META_NODE_LEAK,
                                    "Node is connected to node associated with other MetaNode",
                                    PipelinePart(connections=[connection]),
                                )
                            )
        return errors

    @staticmethod
    def _find_meta_node_start_nodes(meta_node: MetaNode):
        """Finds all start nodes based on a MetaNode
        Finds all nodes without ingoing connections that are connected to
        the begin- or endNode of the meta_node, if they are part of this subpipeline
        Args:
            meta_node: The meta_node which contains the subpipeline
        Returns:
            A list with all start nodes found
        """

        start_nodes: List[Node] = []
        nodes_to_check: deque[Node] = deque(
            [meta_node.begin_node, meta_node.end_node, meta_node.config_node]
        )
        found_nodes: set[Node] = set()
        while len(nodes_to_check) > 0:
            node_to_check = nodes_to_check.pop()
            if node_to_check not in found_nodes:
                found_nodes.add(node_to_check)
                if len(node_to_check.input_adapters) == 0 or all(
                    len(input_adapter.connections) == 0
                    for input_adapter in node_to_check.input_adapters
                ):
                    start_nodes.append(node_to_check)
                if node_to_check != meta_node.begin_node:
                    for input_adapter in node_to_check.input_adapters:
                        for connection in input_adapter.connections:
                            nodes_to_check.append(
                                connection.output_property.adapter.node
                            )
                if node_to_check != meta_node.end_node:
                    for output_adapter in node_to_check.output_adapters.values():
                        for connection in output_adapter.connections:
                            nodes_to_check.append(
                                connection.input_property.adapter.node
                            )
        return start_nodes

    def _check_types(self) -> List[PipelineParseError]:
        """Checks that all types are compatible
        Especially checks that the result of a merge is a list, and that there is
        an Iterable before a split
        Returns:
            All found type errors
        """

        errors: List[PipelineParseError] = []
        for node in self.nodes.values():
            for output_adapter in node.node.output_adapters.values():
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
        Returns:
            A list with all found errors
        """

        errors: List[PipelineParseError] = []
        for node in self.nodes.values():
            properties: Optional[Set[InputProperty]] = None
            if (
                len(node.node.input_adapters) == 0
                and len(node.node.schema.input_variables) > 0
            ):
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.MISSING_INPUT_ADAPTERS,
                        "A node with a schema with at least one input property must have at least one InputAdapter",
                        PipelinePart(nodes=[node.node]),
                    )
                )
            for input_adapter in node.node.input_adapters:
                adapter_properties = {
                    prop for prop in input_adapter.properties.values()
                }
                if properties is None:
                    properties = adapter_properties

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
        ignore_markers = SelectMarkerSetCollection()
        has_updates: bool = True
        select_split_state_backup = {
            node.node: copy.copy(node.select_split_state)
            for node in self.nodes.values()
        }
        counter = 0
        while has_updates:
            counter += 1
            self._clear_select_markers()
            errors = self._update_select_markers(ignore_markers)
            cyclic_errors, new_ignore_markers = self._update_cyclic_select_markers(
                ignore_markers
            )
            errors += cyclic_errors
            new_select_split_state_backup = {
                node.node: copy.copy(node.select_split_state)
                for node in self.nodes.values()
            }
            has_updates = (
                select_split_state_backup != new_select_split_state_backup
                or ignore_markers != new_ignore_markers
            )
            select_split_state_backup = new_select_split_state_backup
            ignore_markers = new_ignore_markers

        return errors

    def _clear_select_markers(self) -> None:
        """Removes all select markers
        Removes all select markers and therefore resets
        that part of the pipeline evaluation
        also removes ignored InputAdapters
        """

        for node in self.nodes.values():
            node.select_split_state.select_marker_set_collection = None
            node.select_split_state.ignored_adapters = set()

    def _update_select_markers(
        self, ignore_markers: SelectMarkerSetCollection
    ) -> List[PipelineParseError]:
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
                result = self._update_node_select_markers(node, ignore_markers)
                errors += result.errors
                has_updates |= result.has_updates

        return errors

    def _calc_input_adapter_selection_marker_set_collection(
        self, input_adapter: InputAdapter, ignore_markers: SelectMarkerSetCollection
    ) -> Tuple[Optional[SelectMarkerSetCollection], List[PipelineParseError]]:
        """Calculates the SelectionMarkerSetCollection of an InputAdapter
        the first value is only returned if no conflict occurred
        the UpdateResult is only returned, if a conflict occurred
        Args:
            input_adapter: The InputAdapter to calculate the SelectionMarkerSetCollection for
            ignore_markers: The current List of global SelectMarkerSets which can be ignored
                because they cause loops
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
                return None, [
                    PipelineParseError(
                        PipelineParseErrorType.LOOP_WITHOUT_SECONDARY_INPUT_ADAPTER,
                        "A loop which uses no secondary input adapter was found.",
                        PipelinePart(connections=[connection]),
                    )
                ]

        property_select_marker_collectionss: Dict[
            InputProperty, SelectMarkerSetCollection
        ] = {}
        for input_property in input_adapter.properties.values():
            property_connections = [
                connection
                for connection in input_adapter.connections
                if connection.input_property == input_property
            ]
            new_property_select_marker_collections = SelectMarkerSetCollection()
            for connection in property_connections:
                input_select_marker_collections = copy.copy(
                    self.nodes[
                        connection.output_property.adapter.node
                    ].select_split_state.select_marker_set_collection
                )
                for (
                    input_select_marker_set
                ) in input_select_marker_collections.marker_sets:
                    input_select_marker_set.add_marker(
                        SelectMarker(connection.output_property)
                    )
                    if new_property_select_marker_collections.has_overlapping_selection_marker_set(
                        input_select_marker_set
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
                        new_property_select_marker_collections.add_marker_set(
                            input_select_marker_set, ignore_markers
                        )

            property_select_marker_collectionss[
                input_property
            ] = new_property_select_marker_collections

        property_select_marker_set_collections = list(
            property_select_marker_collectionss.values()
        )
        result_select_marker_collections = property_select_marker_set_collections.pop()
        for prop_select_marker_collections in property_select_marker_set_collections:
            result_select_marker_collections = (
                result_select_marker_collections.intersect(
                    prop_select_marker_collections
                )
            )

        if len(result_select_marker_collections.marker_sets) == 0:
            return None, [
                PipelineParseError(
                    PipelineParseErrorType.UNREACHABLE_NODE,
                    "InputAdapter of the node cannot be reached, mutually exclusive conditions for properties",
                    PipelinePart(input_adapters=[input_adapter]),
                )
            ]
        return result_select_marker_collections, []

    def _update_node_select_markers(
        self, node: ParsedNode, ignore_markers: SelectMarkerSetCollection
    ) -> _UpdateResult:
        """Updates the selection markers of a node based on the connections to its primary input adapter
        Args:
            node: The node for which to update the SelectMarkers
            ignore_markers: The current List of global SelectMarkerSets which can be ignored
                because they cause loops
        Returns:
            An UpdateResult containing both if updates occurred and a list of errors
        """

        if node.select_split_state.select_marker_set_collection is not None:
            return _UpdateResult(has_updates=False)
        if node.primary_input_adapter is not None:

            (
                node_select_marker_collections,
                errors,
            ) = self._calc_input_adapter_selection_marker_set_collection(
                node.primary_input_adapter, ignore_markers
            )
            if node_select_marker_collections is not None:
                node.select_split_state.select_marker_set_collection = (
                    node_select_marker_collections
                )
            else:
                return _UpdateResult(False, errors)

        else:
            node.select_split_state.select_marker_set_collection = (
                SelectMarkerSetCollection()
            )
            node.select_split_state.select_marker_set_collection.add_marker_set(
                SelectMarkerSet(), ignore_markers
            )

        return _UpdateResult(has_updates=True)

    def _update_cyclic_select_markers(
        self, ignore_markers: SelectMarkerSetCollection
    ) -> Tuple[List[PipelineParseError], SelectMarkerSetCollection]:
        """Updates the select markers based on loops
        Searches for recursive select markers and updates all
        nodes based on the results, including ignore markers
        Args:
            ignore_markers: The current List of global SelectMarkerSets which can be ignored
                because they cause loops
        Returns:
            A list with all found errors, and the new ignore_markers which are based on
            found resolved cycles
        """

        errors: List[PipelineParseError] = []
        has_updates = True
        new_ignore_markers = None
        while has_updates:
            has_updates = False
            new_ignore_markers = SelectMarkerSetCollection()

            for node in self.nodes.values():
                (
                    update_result,
                    node_ignore_markers,
                ) = self._update_node_cyclic_select_markers(node, ignore_markers)
                has_updates |= update_result.has_updates
                errors += update_result.errors
                if node_ignore_markers is not None:
                    for marker_set in node_ignore_markers.marker_sets:
                        new_ignore_markers.add_marker_set(marker_set, ignore_markers)

        return errors, new_ignore_markers

    def _update_node_cyclic_select_markers(
        self, node: ParsedNode, ignore_markers: SelectMarkerSetCollection
    ) -> Tuple[_UpdateResult, Optional[SelectMarkerSetCollection]]:
        """Updates the select markers and ignore markers of a cyclic node
        Args:
            node: Updates the cyclic SelectMarkers for a specific node
            ignore_markers: The current List of global SelectMarkerSets which can be ignored
                because they cause loops
        Returns:
            A list with all found errors, and the combined SelectMarkerSetCollection
            of all secondary input adapters, used as ignore markers
        """

        secondary_input_adapters = [
            input_adapter
            for input_adapter in node.node.input_adapters
            if input_adapter != node.primary_input_adapter
        ]
        if len(secondary_input_adapters) == 0:
            return _UpdateResult(), None
        adapter_select_marker_collectionss: Dict[
            InputAdapter, SelectMarkerSetCollection
        ] = {}
        for input_adapter in secondary_input_adapters:
            (
                adapter_marker_collection,
                errors,
            ) = self._calc_input_adapter_selection_marker_set_collection(
                input_adapter, ignore_markers
            )
            if adapter_marker_collection is None:
                return _UpdateResult(False, errors), None
            adapter_select_marker_collectionss[
                input_adapter
            ] = adapter_marker_collection

        errors: List[PipelineParseError] = []
        has_updates = False
        combined_select_marker_collections = SelectMarkerSetCollection()
        for (
            adapter,
            adapter_select_marker_collections,
        ) in adapter_select_marker_collectionss.items():
            adapter_errors = []
            for marker_set in adapter_select_marker_collections.marker_sets:
                combined_select_marker_collections.add_marker_set(
                    marker_set, ignore_markers
                )
                adapter_errors += self._check_no_leak(adapter, marker_set)
            if len(adapter_errors) == 0:
                if adapter not in node.select_split_state.ignored_adapters:
                    node.select_split_state.ignored_adapters.add(adapter)
                    has_updates = True
            else:
                errors += adapter_errors

        for marker_set in combined_select_marker_collections.marker_sets:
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

        for adapter_1 in adapter_select_marker_collectionss:
            for adapter_2 in adapter_select_marker_collectionss:
                if adapter_1 != adapter_2:
                    adapter_select_marker_collections_1 = (
                        adapter_select_marker_collectionss[adapter_1]
                    )
                    adapter_select_marker_collections_2 = (
                        adapter_select_marker_collectionss[adapter_2]
                    )
                    if adapter_select_marker_collections_1.has_overlap(
                        adapter_select_marker_collections_2
                    ):
                        errors.append(
                            PipelineParseError(
                                PipelineParseErrorType.MULTIPLE_LOOPS,
                                "Different secondary input adapters overlap in input",
                                PipelinePart(input_adapters=[adapter_1, adapter_2]),
                            )
                        )
        return _UpdateResult(has_updates, errors), combined_select_marker_collections

    def _check_no_leak(
        self, target_adapter: InputAdapter, constraints: SelectMarkerSet
    ) -> List[PipelineParseError]:
        """Checks that a loop does not leak into other loops, or is not resolved
        Checks that a loop does not leak into other secondary InputAdapters.
        Nested loops are supported because secondary InputAdapters which are already
        known to be self-contained are ignored
        Args:
            target_adapter: The InputAdapter which caused the loop, must be reached again
            constraints: One of the possible SelectMarkerSets which leads to the loop
        Returns:
            A list with errors
        """

        errors: List[PipelineParseError] = []
        found_nodes: Set[Node] = set()
        nodes_to_check: deque[Node] = deque([target_adapter.node])
        while len(nodes_to_check) > 0:
            node = nodes_to_check.pop()
            if node not in found_nodes:
                found_nodes.add(node)
                parsed_node = self.nodes[node]
                if parsed_node.select_split_state.select_marker_set_collection.has_overlapping_selection_marker_set(
                    constraints
                ):
                    for output_adapter in node.output_adapters.values():
                        for connection in output_adapter.connections:
                            foreign_node = connection.input_property.adapter.node
                            foreign_parsed_node = self.nodes[foreign_node]
                            connection_marker_set = SelectMarkerSet()
                            connection_marker_set.add_marker(
                                SelectMarker(connection.output_property)
                            )
                            if not constraints.has_conflict(connection_marker_set):
                                if (
                                    connection.input_property.adapter
                                    != foreign_parsed_node.primary_input_adapter
                                    and connection.input_property.adapter
                                    != target_adapter
                                ):
                                    if (
                                        connection.input_property.adapter
                                        not in foreign_parsed_node.select_split_state.ignored_adapters
                                    ):
                                        errors.append(
                                            PipelineParseError(
                                                PipelineParseErrorType.MULTIPLE_LOOPS,
                                                "Loop leaks into other loop, a single "
                                                + "execution path cannot be maintained",
                                                PipelinePart(connections=[connection]),
                                            )
                                        )
                                else:
                                    nodes_to_check.append(foreign_node)

        return errors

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
        merge_select_marker_collections = copy.copy(
            self.nodes[
                connection.output_property.adapter.node
            ].select_split_state.select_marker_set_collection
        )
        for select_marker_set in merge_select_marker_collections.marker_sets:
            select_marker_set.add_marker(SelectMarker(connection.output_property))
        split_select_marker_collections = copy.copy(
            self.nodes[
                merge_marker.adapter.node
            ].select_split_state.select_marker_set_collection
        )
        for select_marker_set in split_select_marker_collections.marker_sets:
            select_marker_set.add_marker(SelectMarker(merge_marker.prop))

        if merge_select_marker_collections != split_select_marker_collections:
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
            dynamic_split_markers: Optional[DynamicSplitMarkerStack] = None
            for connection in property_connections:
                connection_dynamic_split_markers_copy = copy.copy(
                    self.nodes[
                        connection.output_property.adapter.node
                    ].select_split_state.dynamic_split_marker_stack
                )

                if connection.connection_type == ConnectionType.SPLIT:
                    connection_dynamic_split_markers_copy.markers.append(
                        DynamicSplitMarker(connection.output_property)
                    )
                elif connection.connection_type == ConnectionType.MERGE:
                    if len(connection_dynamic_split_markers_copy.markers) == 0:
                        errors.append(
                            PipelineParseError(
                                PipelineParseErrorType.CONFLICTING_SPLIT_MARKERS,
                                "Merge without split found",
                                PipelinePart(connections=[connection]),
                            )
                        )
                    else:
                        merge_marker = (
                            connection_dynamic_split_markers_copy.markers.pop()
                        )
                        errors += self._check_select_marker_for_merge_marker(
                            connection, merge_marker
                        )

                if dynamic_split_markers is None:
                    dynamic_split_markers = connection_dynamic_split_markers_copy
                elif dynamic_split_markers != connection_dynamic_split_markers_copy:
                    errors.append(
                        PipelineParseError(
                            PipelineParseErrorType.CONFLICTING_SPLIT_MARKERS,
                            "Different ingoing connections have different split states",
                            PipelinePart(input_adapters=[input_adapter]),
                        )
                    )

            property_dynamic_split_marker_stacks[
                input_property.identifier
            ] = dynamic_split_markers

        if len(errors) > 0:
            return None, errors

        super_stack: Optional[DynamicSplitMarkerStack] = None
        for (
            property_dynamic_split_markers
        ) in property_dynamic_split_marker_stacks.values():
            if super_stack is None:
                super_stack = property_dynamic_split_markers
            elif super_stack.is_sub(property_dynamic_split_markers):
                pass
            elif property_dynamic_split_markers.is_sub(super_stack):
                super_stack = property_dynamic_split_markers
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
                adapter_dynamic_split_markers, _ = result
                node.select_split_state.dynamic_split_marker_stack = (
                    adapter_dynamic_split_markers
                )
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
                    (
                        primary_adapter_dynamic_split_markers,
                        primary_property_dynamic_split_markers,
                    ) = primary_result
                    primary_property_name_dynamic_split_markers = {
                        prop: primary_property_dynamic_split_markers[prop]
                        for prop in primary_property_dynamic_split_markers
                    }
                    for input_adapter in node.node.input_adapters:
                        if input_adapter != node.primary_input_adapter:
                            errors += self._check_secondary_input_adapter_split_markers(
                                input_adapter,
                                node,
                                primary_property_name_dynamic_split_markers,
                            )
        return errors

    def _check_secondary_input_adapter_split_markers(
        self,
        input_adapter: InputAdapter,
        node: ParsedNode,
        primary_property_name_dynamic_split_markers,
    ):
        """Checks the split markers of a secondary input adapter
        Checks that the split state of each adapter matches the state of the
        primary input adapter
        Args:
            input_adapter: The InputAdapter which is checked
            node: Contains the specified InputAdapter
            primary_property_name_dynamic_split_markers: split marker state for each
                property of the primary InputAdapter
        Returns:
            A list of errors
        """

        errors: List[PipelineParseError] = []
        (
            secondary_result,
            secondary_errors,
        ) = self._calc_input_adapter_dynamic_split_marker_stack(input_adapter)
        errors += secondary_errors
        if secondary_result is not None:
            (
                secondary_adapter_dynamic_split_markers,
                secondary_property_dynamic_split_markers,
            ) = secondary_result
            for prop in secondary_property_dynamic_split_markers:
                if (
                    secondary_property_dynamic_split_markers[prop]
                    != primary_property_name_dynamic_split_markers[prop]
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

    def _check_meta_node_end_nodes(
        self, pipeline: MetaPipeline
    ) -> List[PipelineParseError]:
        """Checks that all endNodes have no select and split markers
        Checks that all Nodes that are endNode of any of the MetaNodes
        in the provided MetaPipeline have no select or split markers.
        Must be called after dynamic split markers and select markers were generated
        Args:
            pipeline: The MetaPipeline to check
        Returns:
            The list of found errors
        """

        errors: List[PipelineParseError] = []
        for meta_node in pipeline.meta_nodes:
            end_node = self.nodes[meta_node.end_node]
            if (
                len(
                    end_node.select_split_state.select_marker_set_collection.marker_sets
                )
                == 0
            ):
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.META_NODE_END_NODE_ILLEGAL_SELECT_SPLIT_STATE,
                        "MetaNode end node is not reachable",
                        PipelinePart(nodes=[end_node.node]),
                    )
                )
            elif (
                len(
                    end_node.select_split_state.select_marker_set_collection.marker_sets
                )
                > 1
                or len(
                    end_node.select_split_state.select_marker_set_collection.marker_sets[
                        0
                    ].markers
                )
                != 0
            ):
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.META_NODE_END_NODE_ILLEGAL_SELECT_SPLIT_STATE,
                        "MetaNode end node cannot be reached in any case",
                        PipelinePart(nodes=[end_node.node]),
                    )
                )
            elif (
                len(end_node.select_split_state.dynamic_split_marker_stack.markers) > 0
            ):
                errors.append(
                    PipelineParseError(
                        PipelineParseErrorType.META_NODE_END_NODE_ILLEGAL_SELECT_SPLIT_STATE,
                        "MetaNode end node has split state",
                        PipelinePart(nodes=[end_node.node]),
                    )
                )
        return errors


class _UpdateResult:
    """The result of a update process
    Has a list of errors, and a bool to check if any updates happened"""

    has_updates: bool
    """True if updates occurred"""
    errors: List[PipelineParseError]
    """A list of errors"""

    def __init__(
        self,
        has_updates: bool = False,
        errors: Optional[List[PipelineParseError]] = None,
    ):
        """Creates a new _UpdateResult
        Args:
            has_updates: True if updates happend, defaults to False
            errors: List of errors which occured, defaults to []
        """
        self.has_updates = has_updates
        self.errors = errors or []

    @property
    def has_errors(self):
        """True if there are errors"""
        return len(self.errors) > 0
