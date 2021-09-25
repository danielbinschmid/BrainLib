import { Config } from "vuetify";


export enum ConfigType {
    STRING = "str",
    INT = "int",
    FLOAT = "float",
    BOOL = "bool",
    INTLIST = "List[int]",
    FLOATLIST = "List[float]",
    BOOLLIST = "List[bool]",
    STRINGLIST = "List[str]",
}


export interface ParamValue{
    index: number, 
    value: string
}

export interface ConfigParam{
    type: ConfigType,
    paramId: string
    defaultValue?: string | number | boolean | string[] | number[] | boolean[] | null
}

export interface MetaNode{
    id: string
    params: ConfigParam[]
}

export interface BooleanList{
    booleans: boolean[]
}
