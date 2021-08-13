import { InputAdapterData, OutputAdapterData } from "./AdapterData";
import { NodeData } from "./NodeData";

export interface DetailedNodeData extends NodeData {
    name: string,
    schema?: string,
    inputAdapters: InputAdapterData[],
    outputAdapters: OutputAdapterData[]
}