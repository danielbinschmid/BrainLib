import { ConnectionData } from "./ConnectionData";
import { MetaNodeData } from "./MetaNodeData";

export interface MetaPipelineData {
    metaNodes: MetaNodeData[]
    connections: ConnectionData[],
}