import { NodeData } from "./NodeData";

export interface AdapterData extends NodeData {
    id: string
}

export interface InputAdapterData extends AdapterData {

}

export interface OutputAdapterData extends AdapterData {
    case: string | null
}

export enum ConfigType {
    INT = "int",
    FLOAT = "float",
    BOOL = "bool",
    STRING = "string",
    INT_LIST = "List[int]",
    FLOAT_LIST = "List[float]",
    BOOL_LIST = "List[bool]",
    STRING_LIST = "List[string]",
}

export type ConfigVariables = Record<string, {
    type: ConfigType, 
    defaultValue: string
}>

export interface ConfigAdapterData extends AdapterData {
    variables: ConfigVariables
}