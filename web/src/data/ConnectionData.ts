import { PropertyData } from "./PropertyData";

export interface ConnectionData {
    inputProperty: PropertyData,
    outputProperty: PropertyData,
    connectionType: ConnectionType
}

export enum ConnectionType {
    SPLIT = "SPLIT",
    MERGE = "MERGE",
    NO_SPLIT = "NO_SPLIT"
}