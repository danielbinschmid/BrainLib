export interface ArrayOfMetaPipelineSummaries {
    array: MetaPipelineSummary[];
}
export interface ArrayOfNodeSchemaIDs {
    array: string[];
}
export interface ArrayOfPipelineExecutions {
    array: PipelineExecution[];
}
export interface ConfigAdapter {
    id: string;
    position?: Position;
    variables: ConfigParam[];
}
export interface ConfigParam {
    identifier: string;
    type: "String" | "Int" | "Float" | "Bool" | "List[string]" | "List[int]" | "List[float]" | "List[bool]";
    defaultValue?: string | number | boolean | string[] | number[] | boolean[];
}
export interface ConfigParamValues {
    identifier: string;
    values: (string | number | boolean | string[] | number[] | boolean[])[];
}
export interface Connection {
    type: "NoSplit" | "Merge" | "Split";
    inputProperty: Property;
    outputProperty: Property;
}
export interface DataFrame {
    id: number;
    data: (string | number | boolean | string[] | number[] | boolean[])[];
    dataType: {
        [name: string]: "String" | "Int" | "Float" | "Bool" | "List[string]" | "List[int]" | "List[float]" | "List[bool]";
    };
}
export interface Error {
    code: string;
    message: string;
}
export interface ExecutionID {
    id: string;
}
export interface InputAdapter {
    id: string;
    position?: Position;
}
export interface MetaNode {
    id: string;
    beginNodeID: string;
    endNodeID: string;
    configAdapter: ConfigAdapter;
    nodes: Node[];
    connections: Connection[];
    position?: Position;
}
export interface MetaNodeConfig {
    id: string;
    extendedParams: ConfigParamValues[];
}
export interface MetaNodeConfigSchema {
    id: string;
    configSchema: {
        [name: string]: ConfigParam;
    };
}
export interface MetaPipeline {
    id: string;
    description: string;
    metaNodes: MetaNode[];
    connections: Connection[];
}
export interface MetaPipelineConfig {
    extendedConfigs: MetaNodeConfig[];
}
export interface MetaPipelineConfigSchema {
    metaNodeConfigSchemas: MetaNodeConfigSchema[];
}
export interface MetaPipelineConfigSet {
    metaPipelineConfigs: MetaPipelineConfig[];
}
export interface MetaPipelineSummary {
    id: string;
    description: string;
    validationResult: PipelineValidationResult;
}
export interface Node {
    id: string;
    position?: Position;
    nodeSchemaID: string;
    inputAdapters: InputAdapter[];
    outputAdapters: OutputAdapter[];
}
export interface NodeSchema {
    id: string;
    inputVariables: Variable[];
    outputVariables: {
        case?: string | null;
        variables?: Variable[];
    }[];
}
export interface OutputAdapter {
    id: string;
    case: string | null;
    position?: Position;
}
export interface PipelineExecution {
    id: string;
    executionStatus: "Initializing" | "Pending" | "Running" | "Paused" | "Failed" | "Success";
    dataFrameID?: string;
    metaPipelineID: string;
    metaPipelineConfigSet: MetaPipelineConfigSet;
}
export interface PipelineExecutionStatus {
    id: string;
    executionStatus: "Initializing" | "Pending" | "Running" | "Paused" | "Failed" | "Success";
    dataFrameID?: string;
    metaPipelineID: string;
}
export interface PipelineValidationError {
    message: string;
    affectedConnections?: Connection[];
    affectedInputAdapters?: string[];
    affectedOutputAdapters?: string[];
    affectedInputProperties?: Property[];
    affectedOutputProperties?: Property[];
    affectedConfigAdapters?: string[];
    affectedNodes?: string[];
    affectedMetaNodes?: string[];
}
export interface PipelineValidationResult {
    validationResult: boolean;
    pipelineValidationError?: PipelineValidationError;
}
export interface Position {
    x: number;
    y: number;
}
export interface Property {
    identifier: string;
    adapterID: string;
}
export interface Variable {
    identifier: string;
    type: string;
}