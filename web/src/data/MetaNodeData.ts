import { ConfigAdapterData } from "./AdapterData";
import { ConnectionData } from "./ConnectionData";
import { DetailedNodeData } from "./DetailedNodeData";
import { NodeData } from "./NodeData";

export interface MetaNodeData extends NodeData {
    name: string,
    nodes: DetailedNodeData[],
    connections: ConnectionData[],
    beginNode: string,
    endNode: string,
    configAdapter: ConfigAdapterData
}
