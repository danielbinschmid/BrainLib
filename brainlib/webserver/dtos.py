from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional, Union, Any
from enum import Enum
from brainlib.pipeline import Position, ConnectionType, NodeSchema, MetaPipeline, Variable
import re


@dataclass
class IdentifiableDTO:
    """DTO which defines an id"""

    id: str
    """the unique id of the DTO"""


@dataclass
class MetaPipelineDTO(IdentifiableDTO):
    """DTO which represents a MetaPipeline"""

    description: str
    """the description of the MetaPipeline"""
    metaNodes: List[MetaNodeDTO]
    """the MetaNodes which make up the pipeline"""
    connections: List[ConnectionDTO]
    """connections between MetaNodes"""

    @staticmethod
    def from_meta_pipeline(meta_pipeline: MetaPipeline) -> MetaPipelineDTO:
        """Converts a MetaPipeline to a MetaPipelineDTO

        Args:
            meta_pipeline: The MetaPipeline to convert

        Returns:
            The converted meta_pipeline
        """



@dataclass
class PositionableDTO(IdentifiableDTO):
    """DTO which defines an id and an optional position"""

    position: Optional[Position]
    """optional position, usually used in a graph representation"""


@dataclass
class MetaNodeDTO(PositionableDTO):
    """DTO which represents a MetaNode"""

    beginNode: str
    """id of the beginNode"""
    endNode: str
    """id of the endNode"""
    configAdapter: ConfigAdapterDTO
    """adapter used for configuration"""
    nodes: List[NodeDTO]
    """nodes used in the detailed pipeline of the MetaNode"""
    connections: List[ConnectionDTO]
    """connections between InputAdapters, OutputAdapters and ConfigAdapters"""


@dataclass
class NodeDTO(PositionableDTO):
    """DTO which represents a Node"""

    schema: str
    """id of the schema"""
    inputAdapters: List[InputAdapterDTO]
    """input adapters used to connect the node"""
    outputAdapters: List[OutputAdapterDTO]
    """output adapters used to connect the node, must be present
    for each case in the associated schema"""


@dataclass
class InputAdapterDTO(PositionableDTO):
    """DTO which represents an InputAdapter"""


@dataclass
class OutputAdapterDTO(PositionableDTO):
    """DTO which represents an OutputAdapter"""

    case: Optional[str]
    """case which the OutputAdapter represents"""


@dataclass
class ConnectionDTO:
    """DTO which represents a Connection"""

    type: ConnectionType
    """type of the connection"""
    inputProperty: PropertyDTO
    """defines the end of the connection"""
    outputProperty: PropertyDTO
    """defines the start of the connection"""


@dataclass
class PropertyDTO:
    """DTO used for Connections and contains the adapter and used identifier"""

    identifier: str
    """Name of the property"""
    adapterID: str
    """id of the adapter which has the identifier"""


@dataclass
class ConfigAdapterDTO(PositionableDTO):
    """DTO which represents a ConfigAdapter"""

    variables: List[ConfigVariableDTO]
    """variables which make up the config of the MetaNode"""


@dataclass
class ConfigVariableDTO:
    """DTO which represents a variable used for the configuration of a MetaNode"""

    identifier: str
    """name of the config variable"""
    type: ConfigVariableType
    """type of the config variable"""
    defaultValue: Optional[
        Union[int, str, float, bool, List[int], List[float], List[str], List[bool]]
    ]
    """default value of the config variable, may be None"""


@dataclass
class VariableDTO:
    """Defines a Variable of an InputAdapter or OutputAdapter"""

    identifier: str
    """name of the variable"""
    type: str
    """type of the variable"""

    @staticmethod
    def from_variable(variable: Variable) -> VariableDTO:
        """Converts a Variable to a VariableDTO

        Args:
            variable: The Variable to convert

        Returns:
            The converted variable
        """
        return VariableDTO(
            identifier=variable.identifier,
            type=type_to_str(variable.var_type),
        )


class ConfigVariableType(Enum):
    """Different types of config variables"""

    STRING = "string"
    """string config variable, represented as a string"""
    INT = "int"
    """int config variable, represented as a number"""
    FLOAT = "float"
    """float config variable, represented as a number"""
    BOOL = "bool"
    """bool config variable, represented as a boolean"""
    LIST_STRING = "List[string]"
    """string list config variable, represented as an array of strings"""
    LIST_INT = "List[int]"
    """int list config variable, represented as an array of numbers"""
    LIST_FLOAT = "List[float]"
    """float list config variable, represented as an array of numbers"""
    LIST_BOOL = "List[bool]"
    """bool list config variable, represented as an array of booleans"""


@dataclass
class NodeSchemaDTO(IdentifiableDTO):
    """DTO which represents a NodeSchema"""

    inputVariables: List[VariableDTO]
    """input variables"""
    outputVariables: List[NodeSchemaOutputDTO]
    """output variables"""

    @staticmethod
    def from_node_schema(node_schema: NodeSchema) -> NodeSchemaDTO:
        """Converts a NodeSchema to a NodeSchemaDTO

        Args:
            node_schema: The NodeSchema to convert

        Returns:
            The converted node_schema
        """
        return NodeSchemaDTO(
            id=node_schema.id,
            inputVariables=[
                VariableDTO.from_variable(input_variable)
                for input_variable in node_schema.input_variables
            ],
            outputVariables=[
                NodeSchemaOutputDTO(
                    case=case,
                    variables=[
                        VariableDTO.from_variable(output_variable)
                        for output_variable in output_variables
                    ],
                )
                for case, output_variables in node_schema.output_variables.items()
            ],
        )


@dataclass
class NodeSchemaOutputDTO:
    """outputVariables part of a NodeSchemaDTO"""

    case: Optional[str]
    """case of the OutputAdapter"""
    variables: List[VariableDTO]
    """output variables"""


def type_to_str(type_: Any) -> str:
    raw_str = str(type_)
    return re.sub(r"(<class\s*')|('>)|([a-zA-Z0-9_]+\.)", "", raw_str)
