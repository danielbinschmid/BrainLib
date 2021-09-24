import { Config } from "vuetify";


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


export interface ParamValue{
    index: number, 
    value: string
}

export interface ConfigParam{
    type: ConfigType,
    param_id: string
    default_value?: string | number | boolean | string[] | number[] | boolean[] | null
}

export interface MetaNode{
    id: string
    params: ConfigParam[]
}

export interface BooleanList{
    booleans: boolean[]
}
