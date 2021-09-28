from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Union, Any, Dict, Set
from enum import Enum
from brainlib.pipeline import (
    Position,
    ConnectionType,
    NodeSchema,
    MetaPipeline,
    Variable,
    Node,
    MetaNode,
    ConfigParam,
    InputAdapter,
    OutputAdapter,
    MetaNodeConfigSchema,
    Connection,
    Adapter,
    Property,
    default_node_schema,
    MetaPipelineConfigSet,
    MetaPipelineConfig,
    MetaNodeConfig,
    ConfigParamValues,
    MetaPipelineResults,
    MetaPipelineConfigSchema,
    type_to_str,
)
from collections import deque, defaultdict
from typing_utils import issubtype

from brainlib.pipeline.constraints import PipelineParseError
from brainlib.pipeline.execution import PipelineExecutionStatus, PipelineExecution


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

    def to_meta_pipeline(self, node_schemas: Dict[str, NodeSchema]) -> MetaPipeline:
        """Converts this DTO to a MetaPipeline

        Returns:
            The newly created MetaPipeline
        """
        meta_nodes: Dict[str, MetaNode] = {}
        nodes: Dict[str, Node] = {}
        input_adapters: Dict[str, InputAdapter] = {}
        output_adapters: Dict[str, OutputAdapter] = {}
        for meta_node_dto in self.metaNodes:
            for node_dto in meta_node_dto.nodes:
                node_schema = (
                    node_schemas[node_dto.nodeSchemaID]
                    if node_dto.nodeSchemaID in node_schemas
                    else default_node_schema
                )
                node = Node(node_dto.id, node_schema)
                node.position = node_dto.position
                nodes[node.id] = node
                for output_adapter_dto in node_dto.outputAdapters:
                    if output_adapter_dto.case in node.output_adapters:
                        output_adapter = node.output_adapters[output_adapter_dto.case]
                        output_adapters[output_adapter_dto.id] = output_adapter
                        output_adapter.id = output_adapter_dto.id
                        output_adapter.position = output_adapter_dto.position
                for input_adapter_dto in node_dto.inputAdapters:
                    input_adapter = node.create_input_adapter()
                    input_adapters[input_adapter_dto.id] = input_adapter
                    input_adapter.id = input_adapter_dto.id
                    input_adapter.position = input_adapter_dto.position
            meta_node = MetaNode(
                id_=meta_node_dto.id,
                begin_node=nodes[meta_node_dto.beginNodeID],
                end_node=nodes[meta_node_dto.endNodeID],
                config_schema=meta_node_dto.configAdapter.to_config_schema(),
            )
            meta_node.position = meta_node_dto.position
            meta_node.config_node.position = meta_node_dto.configAdapter.position
            meta_nodes[meta_node.id] = meta_node
            config_output_adapter = meta_node.config_node.output_adapters.get(
                None, None
            )
            if config_output_adapter is not None:
                output_adapters[meta_node_dto.configAdapter.id] = config_output_adapter
                config_output_adapter.id = meta_node_dto.configAdapter.id
            for connection_dto in meta_node_dto.connections:
                output_property = connection_dto.outputProperty
                input_property = connection_dto.inputProperty
                if (
                    output_property.adapterID in output_adapters
                    and output_property.identifier
                    in output_adapters[output_property.adapterID].properties
                    and input_property.adapterID in input_adapters
                    and input_property.identifier
                    in input_adapters[input_property.adapterID].properties
                ):
                    Connection(
                        output_property=output_adapters[
                            connection_dto.outputProperty.adapterID
                        ].properties[connection_dto.outputProperty.identifier],
                        input_property=input_adapters[
                            connection_dto.inputProperty.adapterID
                        ].properties[connection_dto.inputProperty.identifier],
                        connection_type=connection_dto.type,
                    )
        for connection_dto in self.connections:
            output_property = connection_dto.outputProperty
            input_property = connection_dto.inputProperty
            input_node = meta_nodes[connection_dto.inputProperty.adapterID].begin_node
            output_node = meta_nodes[connection_dto.outputProperty.adapterID].end_node
            if (
                len(input_node.input_adapters) == 0
                and len(input_node.schema.input_variables) > 0
            ):
                input_node.create_input_adapter()

            if (
                None in output_node.output_adapters
                and output_property.identifier
                in output_node.output_adapters[None].properties
                and len(input_node.input_adapters) > 0
                and input_property.identifier in input_node.input_adapters[0].properties
            ):
                Connection(
                    output_property=meta_nodes[connection_dto.outputProperty.adapterID]
                    .end_node.output_adapters[None]
                    .properties[connection_dto.outputProperty.identifier],
                    input_property=input_node.input_adapters[0].properties[
                        connection_dto.inputProperty.identifier
                    ],
                    connection_type=connection_dto.type,
                )
        return MetaPipeline(self.id, list(meta_nodes.values()), self.description)

    @staticmethod
    def from_meta_pipeline(meta_pipeline: MetaPipeline) -> MetaPipelineDTO:
        """Converts a MetaPipeline to a MetaPipelineDTO

        Args:
            meta_pipeline: The MetaPipeline to convert

        Returns:
            The converted meta_pipeline
        """

        lookup = nodes_by_meta_node(meta_pipeline)
        meta_nodes_dict: Dict[MetaNode, List[Node]] = defaultdict(lambda: list())
        for node, meta_node in lookup.items():
            meta_nodes_dict[meta_node].append(node)
        meta_node_dtos = []
        pipeline_connection_dtos = []
        for meta_node, nodes in meta_nodes_dict.items():
            connection_dtos = []
            node_dtos = []
            for node in nodes:
                if node != meta_node.config_node:
                    input_adapter_dtos = []
                    output_adapter_dtos = []
                    for input_adapter in node.input_adapters:
                        input_adapter_dtos.append(
                            InputAdapterDTO(
                                id=input_adapter.id, position=input_adapter.position
                            )
                        )
                    for output_adapter in node.output_adapters.values():
                        output_adapter_dtos.append(
                            OutputAdapterDTO(
                                id=output_adapter.id,
                                position=output_adapter.position,
                                case=output_adapter.case,
                            )
                        )
                    node_dtos.append(
                        NodeDTO(
                            id=node.id,
                            position=node.position,
                            nodeSchemaID=node.schema.id,
                            inputAdapters=input_adapter_dtos,
                            outputAdapters=output_adapter_dtos,
                        )
                    )
            for node in nodes:
                if node != meta_node.config_node:
                    for output_adapter in node.output_adapters.values():
                        for connection in output_adapter.connections:
                            foreign_meta_node = lookup[
                                connection.input_property.adapter.node
                            ]
                            if foreign_meta_node == meta_node:
                                connection_dtos.append(
                                    ConnectionDTO(
                                        type=connection.connection_type,
                                        inputProperty=PropertyDTO(
                                            identifier=connection.input_property.identifier,
                                            adapterID=connection.input_property.adapter.id,
                                        ),
                                        outputProperty=PropertyDTO(
                                            identifier=connection.output_property.identifier,
                                            adapterID=connection.output_property.adapter.id,
                                        ),
                                    )
                                )
                            elif (
                                foreign_meta_node.begin_node
                                == connection.input_property.adapter.node
                                and meta_node.end_node == node
                            ):
                                pipeline_connection_dtos.append(
                                    ConnectionDTO(
                                        type=connection.connection_type,
                                        inputProperty=PropertyDTO(
                                            identifier=connection.input_property.identifier,
                                            adapterID=foreign_meta_node.id,
                                        ),
                                        outputProperty=PropertyDTO(
                                            identifier=connection.output_property.identifier,
                                            adapterID=meta_node.id,
                                        ),
                                    )
                                )
            for config_output_adapter in meta_node.config_node.output_adapters.values():
                for connection in config_output_adapter.connections:
                    foreign_meta_node = lookup[connection.input_property.adapter.node]
                    if foreign_meta_node == meta_node:
                        connection_dtos.append(
                            ConnectionDTO(
                                type=connection.connection_type,
                                inputProperty=PropertyDTO(
                                    identifier=connection.input_property.identifier,
                                    adapterID=connection.input_property.adapter.id,
                                ),
                                outputProperty=PropertyDTO(
                                    identifier=connection.output_property.identifier,
                                    adapterID=meta_node.config_node.output_adapters[
                                        None
                                    ].id,
                                ),
                            )
                        )
            meta_node_dtos.append(
                MetaNodeDTO(
                    id=meta_node.id,
                    position=meta_node.position,
                    nodes=node_dtos,
                    connections=connection_dtos,
                    beginNodeID=meta_node.begin_node.id,
                    endNodeID=meta_node.end_node.id,
                    configAdapter=ConfigAdapterDTO.from_meta_node(meta_node),
                )
            )
        return MetaPipelineDTO(
            id=meta_pipeline.id,
            description=meta_pipeline.description,
            metaNodes=meta_node_dtos,
            connections=pipeline_connection_dtos,
        )


@dataclass
class PositionableDTO(IdentifiableDTO):
    """DTO which defines an id and an optional position"""

    position: Optional[Position]
    """optional position, usually used in a graph representation"""


@dataclass
class MetaNodeDTO(PositionableDTO):
    """DTO which represents a MetaNode"""

    beginNodeID: str
    """id of the beginNode"""
    endNodeID: str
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

    nodeSchemaID: str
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

    @staticmethod
    def from_connection(
        connection: Connection, meta_node_adapters: Dict[Adapter, MetaNode]
    ) -> ConnectionDTO:
        """Creates a ConnectionDTO from a connection

        It uses the id of the InputAdapter / OutputAdapter, if the adapter is
        not in meta_node_adapters, otherwise it uses the id of the MetaNode

        Args:
            connection: The Connection to covert
            meta_node_adapters: Defines which Adapters are represented by MetaNodes

        Returns:
            The created ConnectionDTO
        """

        return ConnectionDTO(
            inputProperty=PropertyDTO.from_property(
                connection.input_property, meta_node_adapters
            ),
            outputProperty=PropertyDTO.from_property(
                connection.output_property, meta_node_adapters
            ),
            type=connection.connection_type,
        )


@dataclass
class PropertyDTO:
    """DTO used for Connections and contains the adapter and used identifier"""

    identifier: str
    """Name of the property"""
    adapterID: str
    """id of the adapter which has the identifier"""

    @staticmethod
    def from_property(
        property_: Property, meta_node_adapters: Dict[Adapter, MetaNode]
    ) -> PropertyDTO:
        """Creates a PropertyDTO from a Property

        It uses the id of the associated Adapter if the adapter is not in meta_node_adapters,
        otherwise it uses the id of the MetaNode

        Args:
            property_: The Property to convert
            meta_node_adapters: Defines which Adapters are represented by MetaNodes

        Returns:
            The created PropertyDTO
        """

        return PropertyDTO(
            identifier=property_.identifier,
            adapterID=meta_node_adapters[property_.adapter].id
            if property_.adapter in meta_node_adapters
            else property_.adapter.id,
        )


@dataclass
class ConfigAdapterDTO(PositionableDTO):
    """DTO which represents a ConfigAdapter"""

    variables: List[ConfigParamDTO]
    """variables which make up the config of the MetaNode"""

    def to_config_schema(self) -> MetaNodeConfigSchema:
        """Creates a new MetaNodeConfigSchema

        Returns:
            The created MetaNodeConfigSchema
        """

        return MetaNodeConfigSchema(
            config_params={
                variable.identifier: (
                    config_type_lookup[variable.type],
                    variable.defaultValue,
                )
                for variable in self.variables
            }
        )

    @staticmethod
    def from_meta_node(meta_node: MetaNode) -> ConfigAdapterDTO:
        """Converts a MetaNode to a ConfigAdapterDTO

        Args:
            meta_node: The MetaNode which contains the config schema
                and the config node

        Returns:
            The converted meta_node
        """

        return ConfigAdapterDTO(
            id=meta_node.config_node.output_adapters[None].id
            if len(meta_node.config_node.output_adapters) > 0
            else meta_node.config_node.id,
            position=meta_node.config_node.position,
            variables=[
                ConfigParamDTO.from_config_param(config_param)
                for id_, config_param in meta_node.config_schema.config_params.items()
            ],
        )


@dataclass
class ConfigParamDTO:
    """DTO which represents a variable used for the configuration of a MetaNode"""

    identifier: str
    """name of the config variable"""
    type: ConfigVariableType
    """type of the config variable"""
    defaultValue: Optional[
        Union[int, str, float, bool, List[int], List[float], List[str], List[bool]]
    ]
    """default value of the config variable, may be None"""

    @staticmethod
    def from_config_param(config_param: ConfigParam) -> ConfigParamDTO:
        """Creates a ConfigParamDTO out of a config_param

        Args:
            config_param: The ConfigParam which has type information and a default value

        Returns:
            The created ConfigParamDTO
        """

        config_type = type_to_config_type(config_param.var_type)
        default_value = transform_config_value(config_param.default_value, config_type)
        return ConfigParamDTO(
            identifier=config_param.identifier,
            type=config_type,
            defaultValue=default_value,
        )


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

    STRING = "str"
    """string config variable, represented as a string"""
    INT = "int"
    """int config variable, represented as a number"""
    FLOAT = "float"
    """float config variable, represented as a number"""
    BOOL = "bool"
    """bool config variable, represented as a boolean"""
    LIST_STRING = "List[str]"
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


@dataclass
class MetaPipelineSummaryDTO(IdentifiableDTO):
    """Summary which can be used to display a list of MetaPipelines"""

    description: str
    """the description of the MetaPipeline"""
    validationResult: PipelineValidationResultDTO
    """result of the pipeline validation, including  potential validation errors"""


@dataclass
class PipelineValidationResultDTO:
    """The result of a validation of the pipeline"""

    validationResult: bool
    """True if the MetaPipeline is valid"""
    pipelineValidationError: Optional[PipelineValidationErrorDTO]
    """Optional pipeline error"""


@dataclass
class PipelineValidationErrorDTO:
    """An error which occurred while parsing the pipeline"""

    message: str
    """Message which tells the user what went wrong"""
    affectedConnections: List[ConnectionDTO]
    """affected Connections"""
    affectedInputAdapters: List[str]
    """ids of affected InputAdapters"""
    affectedOutputAdapters: List[str]
    """ids of affected OutputAdapters"""
    affectedInputProperties: List[PropertyDTO]
    """affected input properties"""
    affectedOutputProperties: List[PropertyDTO]
    """affected output properties"""
    affectedConfigAdapters: List[str]
    """ids of affected config adapters"""
    affectedNodes: List[str]
    """ids of affected Nodes"""
    affectedMetaNodes: List[str]
    """ids of affected MetaNodes"""

    @staticmethod
    def from_pipeline_parse_error(
        pipeline_parse_error: PipelineParseError, pipeline: MetaPipeline
    ) -> PipelineValidationErrorDTO:
        """Converts a PipelineParseError to a PipelineValidationErrorDTO

        Uses the pipeline to transform Connections to ConnectionDTOs

        Args:
            pipeline_parse_error: Defines the parsing error
            pipeline: MetaPipeline which caused the error

        Returns:
            A PipelineValidationErrorDTO which represents the provided PipelineParseError
        """

        part = pipeline_parse_error.affected_pipeline_part
        meta_node_adapters: Dict[Adapter, MetaNode] = {}
        config_nodes: Set[Node] = set()
        for meta_node in pipeline.meta_nodes:
            for input_adapter in meta_node.begin_node.input_adapters:
                meta_node_adapters[input_adapter] = meta_node
            for output_adapter in meta_node.end_node.output_adapters.values():
                meta_node_adapters[output_adapter] = meta_node
            config_nodes.add(meta_node.config_node)
        return PipelineValidationErrorDTO(
            message=pipeline_parse_error.message,
            affectedConnections=[
                ConnectionDTO.from_connection(connection, meta_node_adapters)
                for connection in part.connections
            ],
            affectedInputAdapters=[
                input_adapter.id for input_adapter in part.input_adapters
            ],
            affectedOutputAdapters=[
                output_adapter.id for output_adapter in part.output_adapters
            ],
            affectedInputProperties=[
                PropertyDTO.from_property(input_property, meta_node_adapters)
                for input_property in part.input_properties
            ],
            affectedOutputProperties=[
                PropertyDTO.from_property(output_property, meta_node_adapters)
                for output_property in part.output_properties
            ],
            affectedConfigAdapters=[
                node.output_adapters[None].id
                for node in part.nodes
                if node in config_nodes
            ],
            affectedNodes=[node.id for node in part.nodes if node not in config_nodes],
            affectedMetaNodes=[],  # TODO: better implementation in future
        )


@dataclass
class PipelineExecutionStatusDTO(IdentifiableDTO):
    """Current state of a MetaPipeline execution"""

    executionStatus: PipelineExecutionStatus
    """Status of the execution"""
    dataFrameID: Optional[str]
    """Id of the DataFrame with the results"""
    metaPipelineID: str
    """Id of the MetaPipeline which is executed"""
    failureMessage: Optional[str]
    """Message why the execution failed"""
    totalSubExecutions: int
    """The total amount of sub-executions"""
    finishedSubExecutions: int
    """The amount of already finished sub-executions, only relevant if executionStatus is running or paused"""

    @staticmethod
    def from_pipeline_execution(
        pipeline_execution: PipelineExecution,
    ) -> PipelineExecutionStatusDTO:
        """Converts a PipelineExecution to a ExecutionResponseDTO

        Args:
            pipeline_execution: The PipelineExecution to convert

        Returns:
            The newly created ExecutionResponseDTO
        """

        return PipelineExecutionStatusDTO(
            id=pipeline_execution.id,
            executionStatus=pipeline_execution.status,
            dataFrameID=pipeline_execution.id
            if pipeline_execution.result is not None
            else None,
            metaPipelineID=pipeline_execution.pipeline.id,
            failureMessage=pipeline_execution.failure_message,
            totalSubExecutions=pipeline_execution.total_sub_executions,
            finishedSubExecutions=pipeline_execution.finished_sub_executions,
        )


@dataclass
class PipelineExecutionDTO(PipelineExecutionStatusDTO):
    """Execution state with config used for execution"""

    metaPipelineConfigSet: MetaPipelineConfigSetDTO
    """Config on which the Pipeline was executed"""

    @staticmethod
    def from_pipeline_execution(
        pipeline_execution: PipelineExecution,
    ) -> PipelineExecutionDTO:
        """Converts a PipelineExecution to a ExecutionResponseDTO

        Args:
            pipeline_execution: The PipelineExecution to convert

        Returns:
            The newly created ExecutionResponseDTO
        """

        return PipelineExecutionDTO(
            id=pipeline_execution.id,
            executionStatus=pipeline_execution.status,
            dataFrameID=pipeline_execution.id
            if pipeline_execution.result is not None
            else None,
            metaPipelineID=pipeline_execution.pipeline.id,
            metaPipelineConfigSet=MetaPipelineConfigSetDTO.from_meta_pipeline_config_set(
                pipeline_execution.config_set
            ),
            failureMessage=pipeline_execution.failure_message,
            totalSubExecutions=pipeline_execution.total_sub_executions,
            finishedSubExecutions=pipeline_execution.finished_sub_executions,
        )


@dataclass
class MetaPipelineConfigSetDTO:
    """Set of MetaPipelineConfigs"""

    metaPipelineConfigs: List[MetaPipelineConfigDTO]
    """PipelineConfigs which make up this config set"""

    @staticmethod
    def from_meta_pipeline_config_set(
        meta_pipeline_config_set: MetaPipelineConfigSet,
    ) -> MetaPipelineConfigSetDTO:
        """Converts a MetaPipelineConfigSet to a MetaPipelineConfigSetDTO

        Args:
            meta_pipeline_config_set: The MetaPipelineConfigSet to convert

        Returns:
            The newly created MetaPipelineConfigSetDTO
        """

        return MetaPipelineConfigSetDTO(
            metaPipelineConfigs=[
                MetaPipelineConfigDTO.from_meta_pipeline_config(meta_pipeline_config)
                for meta_pipeline_config in meta_pipeline_config_set.configs
            ]
        )

    def to_meta_pipeline_config_set(
        self, meta_pipeline: MetaPipeline
    ) -> MetaPipelineConfigSet:
        """Converts this DTO to a MetaPipelineConfigSet

        Args:
            meta_pipeline: Associated MetaPipeline

        Returns:
            The created MetaPipelineConfigSet
        """

        return MetaPipelineConfigSet(
            meta_pipeline,
            [
                meta_pipeline_config.to_meta_pipeline_config(meta_pipeline)
                for meta_pipeline_config in self.metaPipelineConfigs
            ],
        )


@dataclass
class MetaPipelineConfigSchemaDTO:
    """Config schema of a MetaPipeline"""

    metaNodeConfigSchemas: List[MetaNodeConfigSchemaDTO]
    """Config schema of each MetaNode"""

    @staticmethod
    def from_meta_pipeline_config_schema(
        meta_pipeline_config_schema: MetaPipelineConfigSchema,
    ) -> MetaPipelineConfigSchemaDTO:
        """Converts a MetaPipelineConfigSchema to a MetaPipelineConfigSchemaDTO

        Args:
            meta_pipeline_config_schema: The MetaPipelineConfigSchema to convert

        Returns:
            The newly created MetaPipelineConfigSchemaDTO
        """

        return MetaPipelineConfigSchemaDTO(
            metaNodeConfigSchemas=[
                MetaNodeConfigSchemaDTO.from_meta_node_config_schema(
                    meta_node_config_schema
                )
                for meta_node_config_schema in meta_pipeline_config_schema.node_schemes
            ]
        )


@dataclass
class MetaNodeConfigSchemaDTO(IdentifiableDTO):
    """Config schema of a MetaNode"""

    configSchema: Dict[str, ConfigParamDTO]
    """Config parameters associated with this MetaNode"""

    @staticmethod
    def from_meta_node_config_schema(
        meta_node_config_schema: MetaNodeConfigSchema,
    ) -> MetaNodeConfigSchemaDTO:
        """Converts a MetaNodeConfigSchema to a MetaNodeConfigSchemaDTO

        Args:
            meta_node_config_schema: The MetaNodeConfigSchema to convert

        Returns:
            The newly created MetaNodeConfigSchemaDTO
        """

        return MetaNodeConfigSchemaDTO(
            id=meta_node_config_schema.meta_node.id,
            configSchema={
                identifier: ConfigParamDTO.from_config_param(config_param)
                for identifier, config_param in meta_node_config_schema.config_params.items()
            },
        )


@dataclass
class MetaPipelineConfigDTO:
    """Config on which a Pipeline can be executed"""

    extendedConfigs: List[MetaNodeConfigDTO]
    """MetaNodeConfigs for each MetaNode of the pipeline"""

    @staticmethod
    def from_meta_pipeline_config(
        meta_pipeline_config: MetaPipelineConfig,
    ) -> MetaPipelineConfigDTO:
        """Converts a MetaPipelineConfig to a MetaPipelineConfigDTO

        Args:
            meta_pipeline_config: The MetaPipelineConfig to convert

        Returns:
            The newly created MetaPipelineConfigDTO
        """

        return MetaPipelineConfigDTO(
            extendedConfigs=[
                MetaNodeConfigDTO.from_meta_node_config(meta_node_config)
                for meta_node_config in meta_pipeline_config.extended_configs
            ]
        )

    def to_meta_pipeline_config(
        self, meta_pipeline: MetaPipeline
    ) -> MetaPipelineConfig:
        """Converts this DTO to a MetaPipelineConfig

        Args:
            meta_pipeline: Associated MetaPipeline

        Returns:
            The created MetaPipelineConfig
        """

        meta_node_lookup = {
            meta_node.id: meta_node for meta_node in meta_pipeline.meta_nodes
        }
        return MetaPipelineConfig(
            meta_pipeline,
            [
                meta_node_config.to_meta_node_config(
                    meta_node_lookup[meta_node_config.id]
                )
                for meta_node_config in self.extendedConfigs
            ],
        )


@dataclass
class MetaNodeConfigDTO(IdentifiableDTO):
    """Config for a single MetaNode"""

    extendedParams: List[ConfigParamValuesDTO]
    """Values for config parameters of this MetaNodeConfig"""

    @staticmethod
    def from_meta_node_config(meta_node_config: MetaNodeConfig) -> MetaNodeConfigDTO:
        """Converts a MetaNodeConfig to a MetaNodeConfigDTO

        Args:
            meta_node_config: The MetaNodeConfig to convert

        Returns:
            The newly created MetaNodeConfigDTO
        """

        return MetaNodeConfigDTO(
            id=meta_node_config.meta_node.id,
            extendedParams=[
                ConfigParamValuesDTO.from_config_param_values(config_param_values)
                for config_param_values in meta_node_config.extended_params
            ],
        )

    def to_meta_node_config(self, meta_node: MetaNode) -> MetaNodeConfig:
        """Converts this DTO to a MetaNodeConfig

        Args:
            meta_node: Associated MetaNode

        Returns:
            The created MetaNodeConfig
        """

        return MetaNodeConfig(
            meta_node,
            [
                config_param_values.to_config_param_values()
                for config_param_values in self.extendedParams
            ],
        )


@dataclass
class ConfigParamValuesDTO:
    """A list of config parameters for a specific value"""

    identifier: str
    """For which ConfigParam are the values"""
    values: List[
        Union[str, int, float, bool, List[str], List[int], List[float], List[bool]]
    ]
    """Values for a single ConfigParam"""

    @staticmethod
    def from_config_param_values(
        config_param_values: ConfigParamValues,
    ) -> ConfigParamValuesDTO:
        """Converts a ConfigParamValues to a ConfigParamValuesDTO

        Args:
            config_param_values: The ConfigParamValues to convert

        Returns:
            The newly created ConfigParamValuesDTO
        """

        return ConfigParamValuesDTO(
            identifier=config_param_values.identifier, values=config_param_values.values
        )

    def to_config_param_values(self) -> ConfigParamValues:
        """Converts this DTO to a ConfigParamValues

        Returns:
            The created ConfigParamValues
        """

        return ConfigParamValues(self.identifier, self.values)


@dataclass
class DataFrameDTO(IdentifiableDTO):
    """Result of a PipelineExecution"""

    data: List[
        Dict[
            str,
            Union[str, int, float, bool, List[str], List[int], List[float], List[bool]],
        ]
    ]
    """Data of the DataFrame"""
    dataTypes: Dict[str, ConfigVariableType]
    """Static types for each column"""

    @staticmethod
    def from_meta_pipeline_results(
        execution_id: str, meta_pipeline_results: MetaPipelineResults, prefixes: bool
    ) -> DataFrameDTO:
        """Creates a DataFrameDTO based on MetaPipelineResults

        Args:
            execution_id: The id of the execution associated with the dataframe
            meta_pipeline_results: The pipeline execution results that should be mapped
                to a dataframe
            prefixes: Defines if prefixes are added to all identifiers

        Returns:
            The created DataFrameDTO
        """
        data_types = {
            identifier: type_to_config_type(type_)
            for identifier, type_ in meta_pipeline_results.types.items()
        }
        return DataFrameDTO(
            id=execution_id,
            data=[
                {
                    identifier: transform_config_value(value, data_types[identifier])
                    for identifier, value in result_row.items()
                }
                for result_row in meta_pipeline_results.to_list(prefixes)
            ],
            dataTypes=data_types,
        )


@dataclass
class PipelineExecutionInputDTO(IdentifiableDTO):
    """Input to start a PipelineExecution"""

    config: MetaPipelineConfigSetDTO
    """Config for the execution"""


@dataclass
class PlotInputDTO:
    """Used to create/update plots"""

    name: str
    """Name of the plot"""
    executionID: str
    """id of the execution associated with the Plot"""
    type: str
    """The type of the plot"""
    data: Dict[str, Any]
    """Additional data which depends on plot type"""


@dataclass
class PlotDTO(IdentifiableDTO, PlotInputDTO):
    """Plot displayed in the frontend"""


def type_to_config_type(type_: Any) -> ConfigVariableType:
    """Returns the ConfigVariableType based on a type

    If it is unknown, the type is STRING, if it is a list with unknown
    content, the type is LIST_STRING

    Args:
        type_: The type to convert

    Returns:
        The associated config type
    """

    if issubtype(type_, List):
        if issubtype(type_, List[bool]):
            return ConfigVariableType.LIST_BOOL
        elif issubtype(type_, List[int]):
            return ConfigVariableType.LIST_INT
        elif issubtype(type_, List[float]):
            return ConfigVariableType.LIST_FLOAT
        else:
            return ConfigVariableType.LIST_STRING
    else:
        if issubtype(type_, bool):
            return ConfigVariableType.BOOL
        elif issubtype(type_, int):
            return ConfigVariableType.INT
        elif issubtype(type_, float):
            return ConfigVariableType.FLOAT
        else:
            return ConfigVariableType.STRING


config_type_lookup = {
    ConfigVariableType.STRING: str,
    ConfigVariableType.INT: int,
    ConfigVariableType.FLOAT: float,
    ConfigVariableType.BOOL: bool,
    ConfigVariableType.LIST_STRING: List[str],
    ConfigVariableType.LIST_INT: List[int],
    ConfigVariableType.LIST_FLOAT: List[float],
    ConfigVariableType.LIST_BOOL: List[bool],
}
"""Lookup for ConfigType to type"""


def transform_config_value(value: Any, config_type: ConfigVariableType) -> Any:
    """Transforms a value to a config value

    If value is None, returns None
    Does only transform if config_type is STRING or
    LIST_STRING

    Args:
        value: The value to transform
        config_type: The config type to transform to

    Returns:
        Transformed value
    """

    if value is None:
        return None
    elif config_type == ConfigVariableType.STRING:
        return str(value)
    elif config_type == ConfigVariableType.LIST_STRING:
        return [str(item) for item in value]
    else:
        return value


def nodes_by_meta_node(pipeline: MetaPipeline) -> Dict[Node, MetaNode]:
    """Gets all Nodes by MetaNode

    If the Pipeline is invalid for the frontend, takes the best guess:
    The Node is added to the MetaNode to which it is closest
    If a MetaNode does not have a unique start node or end node,
    the MetaNode is ignored

    Args:
        pipeline: The MetaPipeline which should be converted into a
            MetaPipelineDTO

    Returns:
        A dict with the associated MetaNode for each node of the pipeline
    """
    lookup: Dict[Node, MetaNode] = {}
    nodes_to_check: deque[Node] = deque()
    for meta_node in pipeline.meta_nodes:
        if not (
            meta_node.begin_node in lookup
            or meta_node.end_node in lookup
            or meta_node.config_node in lookup
        ):
            lookup[meta_node.begin_node] = meta_node
            lookup[meta_node.end_node] = meta_node
            lookup[meta_node.config_node] = meta_node
    for node in lookup:
        nodes_to_check.appendleft(node)
    while len(nodes_to_check) > 0:
        current = nodes_to_check.pop()
        meta_node = lookup[current]
        adjacents: Set[Node] = set()
        for output_adapter in current.output_adapters.values():
            for connection in output_adapter.connections:
                adjacents.add(connection.input_property.adapter.node)
        for input_adapter in current.input_adapters:
            for connection in input_adapter.connections:
                adjacents.add(connection.output_property.adapter.node)
        for adjacent in adjacents:
            if adjacent not in lookup:
                nodes_to_check.appendleft(adjacent)
                lookup[adjacent] = meta_node
    return lookup
