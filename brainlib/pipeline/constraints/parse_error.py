from __future__ import annotations
from enum import Enum, auto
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

    TOO_MANY_SPLIT_MARKERS = auto()
    """Multiple ingoing connections have split markers"""
    CONFLICTING_SPLIT_MARKERS = auto()
    """An invalid DynamicSplitMarker was found"""
    CONFLICTING_SELECT_MARKERS = auto()
    """"Multiple inputs for same input properties may be available simultaneously"""
    NO_END_NODE = auto()
    """The pipeline has no end node"""
    MISSING_INGOING_CONNECTIONS = auto()
    """An InputProperty has no ingoing connections"""
    MISSING_INPUT_ADAPTERS = auto()
    """A Node with a schema that requires inputs has no InputAdapters"""
    MISSING_CYCLE_CONDITION = auto()
    """A loop is missing a condition"""
    UNREACHABLE_NODE = auto()
    """A node is not reachable"""
    SECONDARY_INPUT_ADAPTER_CONFLICT = auto()
    """A secondary input adapter has a different split state than 
    the primary input adapter"""
    MERGE_MARKER_SELECT_CONFLICT = auto()
    """The select markers at the merge SplitMarker are not identical
    with the select markers at the associated split SplitMarker"""
    CONNECTION_TYPE_CONFLICT = auto()
    """The output type of a connection is not a subtype of the input type"""
    SPLIT_CONNECTION_TYPE_CONFLICT = auto()
    """The output type of a split connection is not an Iterable[InputType]"""
    MERGE_CONNECTION_TYPE_CONFLICT = auto()
    """The input of a merge connection is not a subtype of List[OutputType]"""
    MULTIPLE_LOOPS = auto()
    """Multiple loops happen at once, can cause multiple active executions concurrently"""
    LOOP_WITHOUT_SECONDARY_INPUT_ADAPTER = auto()
    """A loop was found, which uses no secondary input adapter"""
    META_NODE_BEGIN_NODE_SECONDARY_INPUT_ADAPTERS = auto()
    """The beginNode of a MetaNode is invalid"""
    META_NODE_END_NODE_TOO_MANY_CASES = auto()
    """The endNode of a MetaNode is invalid"""
    META_NODE_END_NODE_ILLEGAL_SELECT_SPLIT_STATE = auto()
    """The endNode of a MetaNode has select or split markers"""
    INVALID_META_NODE_CONNECTION = auto()
    """The connection between two MetaNodes is invalid because it has a split or merge marker"""
    META_NODE_LEAK = auto()
    """Two MetaNodes are connected with an illegal connection"""
    UNKNOWN_NODE = auto()
    """A Node was found, which is not part of any MetaNode"""
    INVALID_BEGIN_NODE = auto()
    """The beginNode of a MetaNode is not valid because an input is connected to another Node 
    from the same MetaNode"""


class PipelineParseError:
    """An error that occurred while parsing the pipeline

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
        """Creates a new PipelineParseError

        Args:
            error_type: The type of the error
            message: A human readable message which describes the error
            affected_pipeline_part: The part of the pipeline which caused the error
        """
        self.type = error_type
        self.message = message
        self.affected_pipeline_part = affected_pipeline_part

    def __str__(self) -> str:
        return f"{self.type}: {self.message}"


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
