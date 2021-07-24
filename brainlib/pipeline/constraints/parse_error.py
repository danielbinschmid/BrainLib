from __future__ import annotations
from enum import Enum
from typing import Optional
from brainlib.pipeline import (
    InputProperty,
    OutputProperty,
    InputAdapter,
    OutputAdapter,
    Node,
    Connection,
)


class PipelineParseErrorType(Enum):
    """Different type of errors that can occur while checking the pipeline"""

    START_NODE_WITH_INPUT_ADAPTER = 1
    """A provided start node has at least one input adapter"""
    MULTIPLE_END_NODES = 2
    """More than one end node was found"""
    TOO_MANY_SPLIT_MARKERS = 3
    """Multiple ingoing connections have split markers"""
    CONFLICTING_SPLIT_MARKERS = 4
    """An invalid DynamicSplitMarker was found"""
    UNREACHABLE_NODE_FROM_START_NODES = 5
    """Found node that cannot be reached from any start node"""
    CONFLICTING_SELECT_MARKERS = 6
    """"Multiple inputs for same input properties may be available simultaneously"""
    NO_END_NODE = 7
    """The pipeline has no end node"""
    MISSING_INGOING_CONNECTIONS = 8
    """A InputProperty has no ingoing connections"""
    INCOMPATIBLE_INPUT_PROPERTIES = 9
    """Multiple input adapters have different input properties"""
    INVALID_END_NODE = 10
    """An end node is invalid because it has split or select markers"""
    MISSING_CYCLE_CONDITION = 11
    """A loop is missing a condition"""
    UNREACHABLE_NODE = 12
    """A node is not reachable"""
    SECONDARY_INPUT_ADAPTER_CONFLICT = 13
    """A secondary input adapter has a differnt split state than 
    the primary input adapter"""
    NO_START_NODES_PROVIDED = 14
    """The provided start nodes list was empty"""
    MERGE_MARKER_SELECT_CONFLICT = 15
    """The select markers at the merge SplitMarker are not identical
    with the select markers at the associated split SplitMarker"""
    CONNECTION_TYPE_CONFLICT = 16
    """The output type of a connection is not a subtype of the input type"""
    SPLIT_CONNECTION_TYPE_CONFLICT = 17
    """The output type of a split connection is not an Iterable[InputType]"""
    MERGE_CONNECTION_TYPE_CONFLICT = 18
    """The input of a merge connection is not a subtype of List[OutputType]"""
    MULTIPLE_LOOPS = 19
    """Multiple loops happen at once, can cause multiple active executions concurrently"""


class PipelineParseError:
    """A error that occurred while parsing the pipeline

    Can be an error caused by constraints, but also an error caused
    by typing.
    """

    type: PipelineParseErrorType
    """The type of error"""
    message: str
    """A human readable error message"""
    affected_pipeline_part: PipelinePart
    """The part of the pipeline which is affected by the error"""

    def __init__(
        self,
        error_type: PipelineParseErrorType,
        message: str,
        affected_pipeline_part: PipelinePart,
    ):
        self.type = error_type
        self.message = message
        self.affected_pipeline_part = affected_pipeline_part


class PipelinePart:
    """The part of a pipeline causing an error"""

    nodes: list[Node]
    """The Nodes causing the error"""
    connections: list[Connection]
    """The Connections causing the error"""
    input_adapters: list[InputAdapter]
    """The InputAdapters causing the error"""
    output_adapters: list[OutputAdapter]
    """The OutputAdapters causing the error"""
    input_properties: list[InputProperty]
    """The InputProperties causing the error"""
    output_properties: list[OutputProperty]
    """The OutputProperties causing the error"""

    def __init__(
        self,
        nodes: Optional[list[Node]] = None,
        connections: Optional[list[Connection]] = None,
        input_adapters: Optional[list[InputAdapter]] = None,
        output_adapters: Optional[list[OutputAdapter]] = None,
        input_properties: Optional[list[InputProperty]] = None,
        output_properties: Optional[list[OutputProperty]] = None,
    ):
        """Creates a new PipelinePart

        All inputs default to an empty list

        Args:
            nodes: Nodes causing the error, defaults to []
            connections: Connections causing the error, defaults to []
            input_adapters: InputAdapters causing the error, defaults to []
            output_adapters: OutputAdapters causing the error, defaults to []
            input_properties: InputProperties causing the error, defaults to []
            output_properties: OutputProperties causing the error, defaults to []
        """

        self.nodes = nodes or []
        self.connections = connections or []
        self.input_adapters = input_adapters or []
        self.output_adapters = output_adapters or []
        self.input_properties = input_properties or []
        self.output_properties = output_properties or []
