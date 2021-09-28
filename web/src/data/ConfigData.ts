import { Config } from "vuetify";

export interface PositionBool{
    x: number;
    y: number;
    bool: boolean;
}

export interface PositionBoolsVertical{
    positions: PositionBool[];
}

export interface PositionBoolsMetaNode{
    posBoolsVertical: PositionBoolsVertical[];
}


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

export interface ConfigBooleans{
    configValues: BooleanList[]
}

export function convert(str: string): ConfigType {
    for (const entry of Object.values(ConfigType)) {
        if (entry == str) {
            return entry
        }
    }
    throw Error("not known");
}