import { Config } from "vuetify";
import { ConfigType } from "./AdapterData";

export interface ParamValue{
    index: number, 
    value: string
}

export interface ConfigParam{
    type: ConfigType,
    param_id: string
    default_value: any
}

export interface MetaNode{
    id: string
    params: ConfigParam[]
}