import { ConnectionData } from "./ConnectionData";
import { PropertyData } from "./PropertyData";

export interface PipelineValidationError {
    message: string,
    affectedConnections: ConnectionData[],
    affectedInputAdapters: string[],
    affectedOutputAdapters: string[],
    affectedConfigAdapters: string[],
    affectedInputProperties: PropertyData[],
    affectedOutputProperties: PropertyData[],
    affectedNodes: string[],
    affectedMetaNodes: string[],
}