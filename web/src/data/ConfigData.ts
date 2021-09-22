import { Config } from "vuetify";


export enum ConfigType {
    INT = "int",
    FLOAT = "float",
    BOOL = "bool",
    STRING = "string",
    INTLIST = "List[int]",
    FLOATLIST = "List[float]",
    BOOLLIST = "List[bool]",
    STRINGLIST = "List[string]",
}


export interface ParamValue{
    index: number, 
    value: string
}

export interface ConfigParam{
    type: ConfigType,
    paramId: string
    defaultValue?: string | number | boolean | string[] | number[] | boolean[]
}

export interface MetaNode{
    id: string
    params: ConfigParam[]
}

export interface BooleanList{
    booleans: boolean[]
}
