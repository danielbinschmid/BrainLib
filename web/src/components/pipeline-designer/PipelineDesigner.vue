<template>
    <div style="width: 100%; height: 100%; position: relative">
        <pipeline-editor-view 
            :plugin="viewPlugin" 
            style="with: 100%; height: 100%" 
            :createNode="createDetailedNode"
            :createMetaNode="createMetaNode"
            :mode="pipelineDesignerMode"
        />
        <v-navigation-drawer
            absolute
            temporary
            v-model="sidebarActive"
            :width="350"
        >
            <config-properties-option
                class="mt-3"
                :variables="configVariables"
                @update:variables="onConfigVariablesChanged"
            />
        </v-navigation-drawer>
    </div>
</template>

<script lang="ts">
import { Component, Prop, Provide, ProvideReactive, Vue, Watch } from "vue-property-decorator";
import { Editor, NodeInterface } from "@baklavajs/core";
import { ViewPlugin } from "@baklavajs/plugin-renderer-vue";
import { OptionPlugin } from "@baklavajs/plugin-options-vue";
import { InterfaceTypePlugin } from "@baklavajs/plugin-interface-types";
import { Node } from "@baklavajs/core"
import { InputAdapter } from "./pipeline/InputAdapter";
import EventButtonOption from "./components/options/EventButtonOption.vue";
import ConfigPropertiesOption from "./components/options/ConfigPropertiesOption.vue";
import SchemaSelectOption from "./components/options/SchemaSelectOption.vue";
import { OutputAdapter } from "./pipeline/OutputAdapter";
import { ConfigAdapter } from "./pipeline/ConfigAdapter";
import { DetailedNode } from "./pipeline/DetailedNode";
import ConnectionWrapper from "./components/connection/ConnectionWrapper.vue";
import NodeView from "./components/node/Node.vue";
import ContextMenu from "./components/contextmenu/ContextMenu.vue";
import PipelineEditorView, { PipelineDesignerMode } from "./components/PipelineEditor";
import { NameRegistry, nameToString } from "./pipeline/NameRegistry";
import { MetaNode } from "./pipeline/MetaNode";
import { positionOfNode, fromInterfaceName, toOutputInterfaceName, toInputInterfaceName, nodeInterfaceName } from "./util";
import { partition, getKeyByValue } from "@/util";
import { getNodeSchema } from "@/api";
import * as api from "@/data/api";
import { BaseNode } from "./pipeline/BaseNode";
import cytoscape from "cytoscape";
import fcose from 'cytoscape-fcose';

@Component({
    components: {
        PipelineEditorView,
        ConfigPropertiesOption
    }
})
export default class App extends Vue {

    /**
     * The current mode of the PipelineDesigner
     */
    private pipelineDesignerMode: PipelineDesignerMode = PipelineDesignerMode.META;

    /**
     * Is true if the current mode is DETAILED
     */
    private get isDetailedMode(): boolean {
        return this.pipelineDesignerMode == PipelineDesignerMode.DETAILED;
    }

    /**
     * Registry for names, used to prevent duplicate names
     */
    private nameRegistry: NameRegistry = new NameRegistry();

    /**
     * Graph editor main instance
     */
    private editor = new Editor();
    /**
     * Graph editor plugin which renders the graph
     */
    private viewPlugin = new ViewPlugin();

    /**
     * Current loaded MetaPipeline
     */
    private pipeline?: api.MetaPipeline;

    /**
     * If in detailed mode, the current loaded MetaNode
     */
    private metaNode?: string;
    /**
     * Map with all current DetailedNodes in the loaded MetaNode
     * key is the id of the nodes, value is the node object
     */
    private nodes: Map<string, DetailedNode> = new Map();
    /**
     * Map with all input adapters of all current DetailedNode
     * key is the nodeId, value the node object
     */
    private inputAdapters: Map<string, InputAdapter> = new Map();
    /**
     * Map with all output adapters of all current DetailedNode
     * key is the nodeId, value the node object
     */
    private outputAdapters: Map<string, OutputAdapter> = new Map();
    /**
     * The node marked as beginNode of the MetaNode
     */
    private beginNode?: DetailedNode;
    /**
     * The node marked as endNode of the MetaNode
     */
    private endNode?: DetailedNode;
    /**
     * The ConfigAdapter of the MetaNode, only one exists
     * cuncurrently
     */
    private configAdapter?: ConfigAdapter;
    /**
     * Controls if the sidebar is open, defaults to false
     */
    private sidebarActive = false;
    /**
     * List of ConfigVariable displayed in the sidebar
     */
    private configVariables: api.ConfigParam[] | null = null;

    /**
     * Map with all MetaNodes, represents the current state of the MetaPipeline
     * and should therefore be updated to save changes
     * key is the id of the node, value the data used to create the MetaNode
     */
    private metaNodes: Map<string, api.MetaNode> = new Map();

    /**
     * Injects the type of the Connections into the ConnectionWrapper
     */
    @ProvideReactive()
    connectionConnectionTypes: Map<string, "NoSplit" | "Merge" | "Split"> = new Map();

    /**
     * Injects the set connections with errors into the ConnectionWrapper
     */
    @ProvideReactive()
    errorConnections: Set<string> = new Set();

    /**
     * Injects a list of NodeSchemas into the SchemaSelectOption
     * Must be provided from outside
     */    
    @Prop()
    @ProvideReactive("schemas")
    schemas!: string[];

    /**
     * If the pipeline is incorrect, the current validation error
     * null if the pipeline is correct, must be provided from outside
     * and defaults to null
     */
    @Prop({ default: null })
    pipelineValidationError!: api.PipelineValidationError | null;

    /**
     * Used to mark a node as begin node
     */
    @Provide("markAsBeginNode")
    markAsBeginNode: (node: DetailedNode) => any = node => this.markBeginNode(node);
    /**
     * Used to mark a node as end node
     */
    @Provide("markAsEndNode")
    markAsEndNode: (node: DetailedNode) => any = node => this.markEndNode(node);

    /**
     * Called after this component has been mounted
     * Creates and initalized all Graph editor related classes
     * Also adds listeners which listen for new or removed nodes,
     * and also handle which nodes / connections can be removed
     */
    private created(): void {
        this.editor.use(this.viewPlugin);
        this.editor.use(new OptionPlugin());

        const interfaceTypePlugin = new InterfaceTypePlugin();
        this.editor.use(interfaceTypePlugin);

        interfaceTypePlugin.addType("InputAdapter", "var(--v-contrast-base)");
        interfaceTypePlugin.addType("OutputAdapter", "var(--v-contrast-base)");
        interfaceTypePlugin.addType("Property", "var(--v-accent-base)");

        Vue.component("EventButtonOption", EventButtonOption);
        this.viewPlugin.registerOption("EventButtonOption", EventButtonOption);
        Vue.component("SchemaSelectOption", SchemaSelectOption);
        this.viewPlugin.registerOption("SchemaSelectOption", SchemaSelectOption);

        Vue.component("ConnectionWrapper", ConnectionWrapper);
        Vue.component("NodeView", NodeView);
        Vue.component("ContextMenu", ContextMenu);
        this.viewPlugin.components.connection = ConnectionWrapper;
        this.viewPlugin.components.node = NodeView;
        this.viewPlugin.components.contextMenu = ContextMenu;

        this.editor.events.beforeAddConnection.addListener(this, (connection) => {
            if (connection.to.parent.type == "OutputAdapter") {
                for (const existingConnection of this.editor.connections) {
                    if (existingConnection.to.parent.id == connection.to.parent.id) {
                        return false;
                    }
                }
                return true;
            } else if (connection.from.parent.type == "InputAdapter") {
                for (const existingConnection of this.editor.connections) {
                    if (existingConnection.from.parent.id == connection.from.parent.id) {
                        return false;
                    }
                }
                return true;
            }
        });

        this.editor.events.beforeRemoveConnection.addListener(this, (connection) => {
            if (connection.from.parent.type == "DetailedNode") {
                return !this.nodes.has(connection.from.parent.id) || !this.outputAdapters.has((connection.to.parent as OutputAdapter).nodeId);
            } else if (connection.to.parent.type == "DetailedNode") {
                return !this.nodes.has(connection.to.parent.id) || !this.inputAdapters.has((connection.from.parent as InputAdapter).nodeId);
            }
            return true;
        });

        this.editor.events.beforeRemoveNode.addListener(this, (node)  => {
            switch (node.type) {
                case "DetailedNode": {
                    this.nodes.delete(node.id);
                    const nodesToRemove = new Set<Node>();
                    for (const connection of this.editor.connections) {
                        if (connection.from.parent.id == node.id) {
                            nodesToRemove.add(connection.to.parent as Node)
                        } else if (connection.to.parent.id == node.id) {
                            nodesToRemove.add(connection.from.parent as Node);
                        }
                    }
                    for (const toRemove of nodesToRemove) {
                        this.editor.removeNode(toRemove)
                    }
                    return true;
                }
                case "InputAdapter": {
                    this.inputAdapters.delete((node as InputAdapter).nodeId);
                    return true;
                }
                case "OutputAdapter": {
                    for (const connection of this.editor.connections) {
                        if (connection.to.parent.id == node.id) {
                            if (!this.nodes.has(connection.from.parent.id) || (connection.from.parent as DetailedNode).isEditOutputAdapter) {
                                this.outputAdapters.delete((node as OutputAdapter).nodeId);
                                return true;
                            }
                        }
                    }
                    return true;
                }
                default: {
                    return true;
                }
            }
        });

        this.editor.events.addNode.addListener(this, node => {
            if (node.type == "DetailedNode") {
                this.nodes.set(node.id, node as DetailedNode);
            } else if (node.type == "InputAdapter") {
                this.inputAdapters.set((node as InputAdapter).nodeId, node as InputAdapter);
            } else if (node.type == "OutputAdapter") {
                this.outputAdapters.set((node as OutputAdapter).nodeId, node as OutputAdapter);
            }
        });

    }

    /**
     * Called to load a MetaPipeline
     * Async because NodeSchemas are automatically fetched from the server
     * 
     * @param pipeline the MetaPipeline to load, might be modified
     */
    public async loadMetaPipeline(pipeline: api.MetaPipeline): Promise<void> {
        this.pipeline = pipeline;
        this.nameRegistry = new NameRegistry();
        for (const metaNodeData of pipeline.metaNodes) {
            this.nameRegistry.updateName(undefined, metaNodeData.id, true);
            for (const nodeData of metaNodeData.nodes) {
                this.nameRegistry.updateName(undefined, nodeData.id, true);
            }
        }
        await this.loadMetaView();
    }

    /**
     * Exports the current MetaPipeline
     * 
     * @returns the current MetaPipeline, undefined if no MetaPipeline has been loaded
     */
    public getMetaPipeline(): api.MetaPipeline | undefined {
        if (this.pipeline == undefined) {
            return undefined;
        } else {
            this.updateData();
            return this.pipeline;
        }
    }

    /**
     * If this component is in detailed mode, goes back to meta mode and returns true
     * Otherwise returns false
     * 
     * @returns If a back action was performed
     */
    public goBackIfPossible(): boolean {
        if (this.isDetailedMode) {
            this.showMeta();
            return true;
        } else {
            return false;
        }
    }

    /**
     * Auto layouts the graph
     */
    public layoutGraph(): void {
        cytoscape.use(fcose);
        const cy = cytoscape({
            headless: true,
            elements: {
                nodes: this.editor.nodes.map(node => ({
                    data: {
                        id: node.id,
                    },
                    position: positionOfNode(node),
                })),
                edges: this.editor.connections.map(connection => ({
                    data: {
                        id: connection.id,
                        source: connection.from.parent.id,
                        target: connection.to.parent.id
                    }
                }))
            },
        });
        
        cy.elements().layout({
            name: "fcose",
            animate: false,
            nodeRepulsion: () => 4500,
            idealEdgeLength: () => 300,
            edgeElasticity: () => 0.45,
            nodeSeparation: 300,
            stop: () => {
                for (const node of this.editor.nodes) {
                    const cyNode = cy.getElementById(node.id);
                    const position = cyNode.position();
                    (node as any).position.x = position.x;
                    (node as any).position.y = position.y;
                }
            }
        } as any).run();
    }

    /**
     * Helper function to add a Node at a specific position
     * 
     * @param node the Node to add
     * @param position the position on the canvas where to add the Node
     */
    private addNodeAtPos(node: Node, position?: {x: number, y: number} | null): void {
        this.editor.addNode(node);
        position = position ?? {x: 0, y: 0};
        (node as any).position.x = position.x;
        (node as any).position.y = position.y;
    }

    /**
     * Gets the data of the current loaded MetaNode
     * Requires that this component is in DETAILED mode
     * 
     * @returns the MetaNodeData created from the current loaded pipeline part
     * @throws Error if this component is not in DETAILED mode
     */
    private getMetaNodeData(): api.MetaNode {
        if (this.pipelineDesignerMode != PipelineDesignerMode.DETAILED) {
            throw new Error("designer is not in detailed mode");
        }

        return {
            id: this.metaNodes.get(this.metaNode!)!.id,
            nodes: this.editor.nodes.filter(node => node.type == "DetailedNode").map(node => (node as DetailedNode).getData()),
            connections: this.editor.connections
                .filter(connection => connection.from.parent.type != "DetailedNode" && connection.to.parent.type != "DetailedNode")
                .map(connection => ({
                    outputProperty: {
                        adapterID: (connection.from.parent as OutputAdapter).nodeId,
                        identifier: fromInterfaceName(getKeyByValue(connection.from.parent.interfaces, connection.from)!),
                    },
                    inputProperty: {
                        adapterID: (connection.to.parent as InputAdapter).nodeId,
                        identifier: fromInterfaceName(getKeyByValue(connection.to.parent.interfaces, connection.to)!),
                    },
                    type: this.connectionConnectionTypes.get(connection.id) ?? "NoSplit"
                })),
            beginNodeID: this.beginNode!.name,
            endNodeID: this.endNode!.name,
            configAdapter: this.configAdapter!.getData(),
            position: this.metaNodes.get(this.metaNode!)!.position
        }
    }

    /**
     * Shows the DETAILED pipeline view of the 
     * MetaNode associated with id
     * First updates the current data, last updates 
     * the error markers
     * 
     * @param id the id of the MetaNode (not the name!)
     */
    private async showDetails(id: string): Promise<void> {
        this.updateData();
        this.metaNode = id;
        const data = this.metaNodes.get(id);
        if (data != undefined) {
            await this.loadDetailedView(data);
        }
        this.updateErrorMarker();
    }

    /**
     * Shows the META pipeline view
     * First updates the current data, last updates 
     * the error markers
     */
    private async showMeta(): Promise<void> {
        this.updateData();
        await this.loadMetaView();
        this.updateErrorMarker();
        this.onConfigVariablesChanged([]);
    }

    /**
     * Updates the data of this component based on changes on the currently
     * loaded pipeline part
     * If this component is in META mode, all names and connections of (and new/delted)
     * MetaNodes are updated. If this component is in DETAILED mode, the whole data 
     * for the currently loaded MetaNode is replaced
     */
    private updateData(): void {
        if (this.pipeline != undefined) {
            if (this.pipelineDesignerMode == PipelineDesignerMode.META) {
                this.pipeline.metaNodes = this.editor.nodes.map(metaNode => {
                    const data = this.metaNodes.get(metaNode.id)!;
                    data.id = metaNode.name;
                    data.position = positionOfNode(metaNode);
                    return data;
                })
                this.pipeline.connections = this.editor.connections
                    .map(connection => ({
                        outputProperty: {
                            adapterID: connection.from.parent.name,
                            identifier: fromInterfaceName(getKeyByValue(connection.from.parent.interfaces, connection.from)!),
                        },
                        inputProperty: {
                            adapterID: connection.to.parent.name,
                            identifier: fromInterfaceName(getKeyByValue(connection.to.parent.interfaces, connection.to)!),
                        },
                        type: this.connectionConnectionTypes.get(connection.id) ?? "NoSplit"
                    }))
            } else {
                const data = this.getMetaNodeData();
                if (this.metaNode != undefined) {
                    this.metaNodes.set(this.metaNode, data);
                    this.pipeline.metaNodes = [...this.metaNodes.values()];
                }
            }
        }
    }

    /**
     * Clears all nodes and connection on the graph editor,
     * and also resets the loaded detailed pipeline
     */
    private clearNodes(): void {
        for (const connection of [...this.editor.connections]) {
            this.editor.removeConnection(connection);
        }
        for (const node of [...this.editor.nodes]) {
            this.editor.removeNode(node);
        }

        this.inputAdapters.clear();
        this.outputAdapters.clear();
        this.nodes.clear();
        this.connectionConnectionTypes.clear();
    }

    /**
     * Loads the detail view from a specific MetaNodeData
     * First clears old nodes, than adds DetailedNodes and Adapters
     * for the provided MetaNode
     * 
     * @param data the MetaNode whis is loaded
     */
    private async loadDetailedView(data: api.MetaNode): Promise<void> {
        this.pipelineDesignerMode = PipelineDesignerMode.DETAILED;
        this.clearNodes();

        const inputAdapterLookup: Map<string, InputAdapter> = new Map();
        const outputAdapterLookup: Map<string, OutputAdapter | ConfigAdapter> = new Map();

        for (const nodeData of data.nodes) {
            const node = new DetailedNode(
                nodeData.nodeSchemaID ? await getNodeSchema(nodeData.nodeSchemaID) : undefined, 
                this.editor,
                this.nameRegistry.updateName(undefined, nodeData.id, true),
                this.nameRegistry.updateName.bind(this.nameRegistry)
            );
            this.addNodeAtPos(node, nodeData.position);
            if (nodeData.id == data.beginNodeID) {
                this.beginNode = node;
                node.isBeginNode = true;
            }
            if (nodeData.id == data.endNodeID) {
                this.endNode = node;
                node.isEndNode = true;
            }

            for (const inputAdapterData of nodeData.inputAdapters) {
                const inputAdapter = new InputAdapter(inputAdapterData.id);
                this.addNodeAtPos(inputAdapter, inputAdapterData.position);
                inputAdapterLookup.set(inputAdapterData.id, inputAdapter);
                this.editor.addConnection(inputAdapter.getInterface(nodeInterfaceName), node.getInterface("Input"));
            }

            for (const outputAdapterData of nodeData.outputAdapters) {
                const outputAdapter = new OutputAdapter(outputAdapterData.id);
                this.addNodeAtPos(outputAdapter, outputAdapterData.position);
                outputAdapterLookup.set(outputAdapterData.id, outputAdapter);
                outputAdapter.case = outputAdapterData.case;
                this.editor.addConnection(node.getInterface("Output"), outputAdapter.getInterface(nodeInterfaceName));
            }

            node.onSchemaChanged(node.schema);
        }

        const configAdapter = new ConfigAdapter(data.configAdapter, this.showSidebar.bind(this), this.generateConfig.bind(this));
        this.addNodeAtPos(configAdapter, data.configAdapter.position);
        this.configAdapter = configAdapter;
        outputAdapterLookup.set(data.configAdapter.id, configAdapter);

        for (const connectionData of data.connections) {
            const outputAdapter = outputAdapterLookup.get(connectionData.outputProperty.adapterID)!;
            const inputAdapter = inputAdapterLookup.get(connectionData.inputProperty.adapterID)!;
            const connection = this.editor.addConnection(
                outputAdapter.getInterface(outputAdapter.toOutputInterfaceName(connectionData.outputProperty.identifier)),
                inputAdapter.getInterface(inputAdapter.toInputInterfaceName(connectionData.inputProperty.identifier))
            );
            if (connection != undefined) {
                this.connectionConnectionTypes.set(connection.id, connectionData.type);
            }
        }
    }

    /**
     * Loads the meta view of the pipeline
     * First clears all nodes, than adds MetaNodes and connctions
     */
    private async loadMetaView(): Promise<void> {
        this.pipelineDesignerMode = PipelineDesignerMode.META;
        this.clearNodes();
        this.metaNodes.clear();

        const metaNodeLookup: Map<string, MetaNode> = new Map();

        if (this.pipeline != undefined) {
            for (const metaNodeData of this.pipeline.metaNodes) {
                const inputSchemaName = metaNodeData.nodes.find(node => node.id == metaNodeData.beginNodeID)?.nodeSchemaID;
                const inputSchema = inputSchemaName ? await getNodeSchema(inputSchemaName) : undefined;
                const outputSchemaName = metaNodeData.nodes.find(node => node.id == metaNodeData.endNodeID)?.nodeSchemaID;
                const outputSchema = outputSchemaName ? await getNodeSchema(outputSchemaName) : undefined;
                const metaNode = new MetaNode(
                    inputSchema,
                    outputSchema,
                    this.nameRegistry.updateName(undefined, metaNodeData.id, true),
                    this.nameRegistry.updateName.bind(this.nameRegistry),
                    this.showDetails.bind(this)
                );
                this.metaNodes.set(metaNode.id, metaNodeData);
                metaNodeLookup.set(metaNodeData.id, metaNode);
                this.addNodeAtPos(metaNode, metaNodeData.position);
            }

            for (const connectionData of this.pipeline.connections) {
                const outputMetaNode = metaNodeLookup.get(connectionData.outputProperty.adapterID)!;
                const inputMetaNode =  metaNodeLookup.get(connectionData.inputProperty.adapterID)!;
                const connection = this.editor.addConnection(
                    outputMetaNode.getInterface(outputMetaNode.toOutputInterfaceName(connectionData.outputProperty.identifier)),
                   inputMetaNode.getInterface(inputMetaNode.toInputInterfaceName(connectionData.inputProperty.identifier))
                );
            }
        }
    }

    /**
     * Creates a new DetailedNode with the name
     * Node_x
     * 
     * @returns the newly created DetailedNode
     */
    private createDetailedNode(): DetailedNode {
        return new DetailedNode(
            undefined,
            this.editor,
            this.nameRegistry.updateName(undefined, "Node"),
            this.nameRegistry.updateName.bind(this.nameRegistry)
        );
    }

    /**
     * Creates a new MetaNode with the name MetaNode_x
     * Also automatically creates a begin- and endNode,
     * and a ConfigAdapter
     * 
     * @returns the newly created MetaNode
     */
    private createMetaNode(): MetaNode {
        const name = this.nameRegistry.updateName(undefined, "MetaNode");
        const beginNodeData: api.Node = {
            id: nameToString(this.nameRegistry.updateName(undefined, "Node")),
            nodeSchemaID: "",
            position: {
                x: 200,
                y: 200
            },
            inputAdapters: [],
            outputAdapters: []
        };
        const endNodeData: api.Node = {
            id: nameToString(this.nameRegistry.updateName(undefined, "Node")),
            nodeSchemaID: "",
            position: {
                x: 800,
                y: 200
            },
            inputAdapters: [],
            outputAdapters: []
        };
        const configData: api.ConfigAdapter = {
            variables: [],
            position: {
                x: 200,
                y: 400
            },
            id: nameToString(name) + "_config"
        };
        const data: api.MetaNode = {
            id: nameToString(name),
            nodes: [beginNodeData, endNodeData],
            connections: [],
            beginNodeID: beginNodeData.id,
            endNodeID: endNodeData.id,
            configAdapter: configData,
            position: {
                x: 0,
                y: 0
            }
        };
        
        const node =  new MetaNode(
            undefined,
            undefined,
            name,
            this.nameRegistry.updateName.bind(this.nameRegistry),
            this.showDetails.bind(this)
        );
        this.metaNodes.set(node.id, data);
        return node;
    }

    /**
     * Called to show the sidebar with specified 
     * ConfigVariables
     * 
     * @param variables the ConfigVariables to show in the sidebar
     */
    public showSidebar(variables: api.ConfigParam[]): void {
        this.configVariables = variables;
        this.sidebarActive = true;
    }

    /**
     * Automatically generates a config from InputAdapters
     */
    private generateConfig(): void {
        if (this.pipelineDesignerMode == PipelineDesignerMode.DETAILED && this.configAdapter != undefined) {
            const inputAdapterProperties = partition(this.editor.connections.map(connection => connection.to), inputInterface => inputInterface.parent.id);
            const adaptersToConnect: {id: string, nodeInterface: NodeInterface, type: string}[] = [];
            for (const inputAdapter of this.inputAdapters.values()) {
                const schema = inputAdapter.schema;
                if (schema != undefined) {
                    if (inputAdapterProperties.has(inputAdapter.id)) {
                        const connectedInterfaces = new Set(inputAdapterProperties.get(inputAdapter.id)!
                            .map(nodeInterface => fromInterfaceName(getKeyByValue(nodeInterface.parent.interfaces, nodeInterface)!)));
                        for (const variable of schema.inputVariables) {
                            if (!connectedInterfaces.has(variable.identifier)) {
                                adaptersToConnect.push({
                                    id: variable.identifier,
                                    nodeInterface: inputAdapter.getInterface(inputAdapter.toInputInterfaceName(variable.identifier)),
                                    type: variable.type
                                });
                            }
                        }
                    } else {
                        for (const variable of schema.inputVariables) {
                            adaptersToConnect.push({
                                id: variable.identifier,
                                nodeInterface: inputAdapter.getInterface(inputAdapter.toInputInterfaceName(variable.identifier)),
                                type: variable.type
                            });
                        }
                    }
                }
            }
            const configTypes = new Set(["str", "int", "float", "bool", "list[str]", "list[int]", "list[float]", "list[bool]"]);
            const configParams = new Map<string, api.ConfigParam>();
            const configParamList = this.configAdapter.getData().variables;
            const newConnections = new Map<string, NodeInterface[]>();
            for (const configParam of configParamList) {
                configParams.set(configParam.identifier, configParam);
            }
            for (const [name, adapters] of partition(adaptersToConnect.filter(adapter => configTypes.has(adapter.type.toLowerCase())), adapter => adapter.id).entries()) {
                const adaptersByType = partition(adapters, adapter => adapter.type.toLowerCase());
                for (const [type, adaptersOfType] of adaptersByType.entries()) {
                    let paramName: string;
                    if (configParams.has(`${name}_${type}`) && configParams.get(`${name}_${type}`)!.type.toLowerCase() == type) {
                        paramName = `${name}_${type}`;
                    } else if (configParams.has(name) && configParams.get(name)!.type.toLowerCase() == type) {
                        paramName = name;
                    } else if (adaptersByType.size == 1 && !configParams.has(name)) {
                        configParamList.push({
                            identifier: name,
                            type: this.typeToConfigType(type)
                        });
                        paramName = name;
                    } else {
                        paramName = `${name}_${type}`
                        configParamList.push({
                            identifier: paramName,
                            type: this.typeToConfigType(type)
                        });
                    }
                    newConnections.set(paramName, adaptersOfType.map(adapter => adapter.nodeInterface));
                }
            }
            this.configAdapter.stateChanged(configParamList);
            for (const [paramName, nodeInterfaces] of newConnections.entries()) {
                const configInterface = this.configAdapter.getInterface(this.configAdapter.toOutputInterfaceName(paramName));
                for (const nodeInterface of nodeInterfaces) {
                    this.editor.addConnection(configInterface, nodeInterface);
                }
            }
        }
    }

    /**
     * Converts a type to a config type
     * 
     * @param type: The type to convert, should be a config type in lowercase
     * @returns the converted config type
     */
    private typeToConfigType(type: string): "str" | "int" | "float" | "bool" | "List[str]" | "List[int]" | "List[float]" | "List[bool]" {
        switch(type) {
            case "str":
            case "int":
            case "float":
            case "bool": {
                return type;
            }
            case "list[str]": {
                return "List[str]";
            }
            case "list[int]": {
                return "List[int]";
            }
            case "list[float]": {
                return "List[float]";
            }
            case "list[bool": {
                return "List[bool]";
            }
            default: {
                throw Error("unknown type");
            }
        }
    }

    /**
     * Called whenever the ConfigVariables in the sidebar change
     * calls onConfigVariablesChanged on the affected ConfigAdapter
     * 
     * @param variables the new ConfigVariables
     */
    private onConfigVariablesChanged(variables: api.ConfigParam[]): void {
        this.configAdapter?.onConfigVariablesChanged(variables);
    }

    /**
     * Watches deep for changes on pipelineValidationError
     * and updates the pipeline if changes occur
     */
    @Watch("pipelineValidationError", { deep: true })
    private pipelineValidationErrorChanged(): void {
        this.updateErrorMarker();
    }

    /**
     * Updates all error markers which show which part of the 
     * pipeline failed
     */
    private updateErrorMarker(): void {
        this.updateNodeErrorMarker();
        this.updateConnectionErrorMarker();
    }

    /**
     * Updates the error markers associated with Nodes and Properties
     */
    private updateNodeErrorMarker(): void {
        if (this.pipelineValidationError != null) {
            const affectedInputProperties = partition(this.pipelineValidationError.affectedInputProperties ?? [], property => property.adapterID);
            const affectedOutputProperties = partition(this.pipelineValidationError.affectedOutputProperties ?? [], property => property.adapterID);
            if (this.pipelineDesignerMode == PipelineDesignerMode.DETAILED) {
                const affectedDetailedNodes = new Set(this.pipelineValidationError.affectedNodes);
                const affectedNodes = new Set([
                    ...[...this.nodes.values()].filter(node => affectedDetailedNodes.has(node.name)).map(node => node.id)
                ]);
                for (const node of this.nodes.values()) {
                    (node as any).customClasses = affectedNodes.has(node.id) ? "error-node" : "";
                }
                const affectedInputAdapters = new Set(this.pipelineValidationError.affectedInputAdapters);
                for (const inputAdapter of this.inputAdapters.values()) {
                    (inputAdapter as any).customClasses = affectedInputAdapters.has(inputAdapter.nodeId) ? "error-node" : "";
                    inputAdapter.errorInputInterfaces = new Set(affectedInputProperties.get(inputAdapter.nodeId)?.map(data => inputAdapter.toInputInterfaceName(data.identifier)) ?? []);
                }
                const affectedOutputAdapters = new Set(this.pipelineValidationError.affectedOutputAdapters);
                for (const outputAdapter of this.outputAdapters.values()) {
                    (outputAdapter as any).customClasses = affectedOutputAdapters.has(outputAdapter.nodeId) ? "error-node" : "";
                    outputAdapter.errorOutputInterfaces = new Set(affectedOutputProperties.get(outputAdapter.nodeId)?.map(data => outputAdapter.toOutputInterfaceName(data.identifier)) ?? []);
                }
                const affectedConfigAdapters = new Set(this.pipelineValidationError.affectedConfigAdapters);
                (this.configAdapter as any).customClasses = affectedConfigAdapters.has(this.configAdapter!.nodeId) ? "error-node" : "";
                this.configAdapter!.errorOutputInterfaces = new Set(affectedOutputProperties.get(this.configAdapter!.nodeId)?.map(data => this.configAdapter!.toOutputInterfaceName(data.identifier)) ?? []);
            } else {
                const affectedMetaNodes = new Set(this.pipelineValidationError.affectedMetaNodes);
                for (const node of this.editor.nodes) {
                    if (node.type == "MetaNode") {
                        const metaNode = node as MetaNode;
                        (node as any).customClasses = affectedMetaNodes.has(metaNode.name) ? "error-node" : "";
                        metaNode.errorInputInterfaces = new Set(affectedInputProperties.get(metaNode.name)?.map(data => metaNode.toInputInterfaceName(data.identifier)) ?? []);
                        metaNode.errorOutputInterfaces = new Set(affectedOutputProperties.get(metaNode.name)?.map(data => metaNode.toOutputInterfaceName(data.identifier)) ?? []);
                    }
                }
            }
        } else {
            for (const node of this.editor.nodes) {
                (node as any).customClasses = "";
                const baseNode = node as BaseNode;
                baseNode.errorInputInterfaces = new Set();
                baseNode.errorOutputInterfaces = new Set();
            }
        }
    }

    /**
     * Updates the error markers associated with Connections
     */
    private updateConnectionErrorMarker(): void {
        const errorConnections = new Set<string>();
        if (this.pipelineValidationError != null)
        for (const connection of this.editor.connections) {
            if (connection.to.parent.type == "InputAdapter") {
                for (const errorConnection of this.pipelineValidationError.affectedConnections ?? []) {
                    if (
                        connection.to.parent.id == errorConnection.inputProperty.adapterID
                        && connection.from.parent.id == errorConnection.outputProperty.adapterID
                        && fromInterfaceName(getKeyByValue(connection.to.parent.interfaces, connection.to)!) == errorConnection.inputProperty.identifier
                        && fromInterfaceName(getKeyByValue(connection.from.parent.interfaces, connection.from)!) == errorConnection.outputProperty.identifier
                    ) {
                        errorConnections.add(connection.id);
                    }
                }
            }
        }
        this.errorConnections = errorConnections;
    }

    /**
     * Marks a node as begin node
     */
    private markBeginNode(node: DetailedNode): void {
        if (this.beginNode != undefined &&  this.beginNode != node) {
            this.beginNode.isBeginNode = false;
            this.beginNode = node;
            this.beginNode.isBeginNode = true;
        }
    }

    /**
     * Marks a node as end node
     */
    private markEndNode(node: DetailedNode): void {
        if (this.endNode != undefined &&  this.endNode != node) {
            this.endNode.isEndNode = false;
            this.endNode = node;
            this.endNode.isEndNode = true;
        }
    }
}

</script>

<style>
.error-node .__title {
    background: var(--v-error-base) !important;
}

.node-editor .background {
    background-color: unset !important;
    background-image: linear-gradient(var(--v-contrast-base) 2px, transparent 2px),
        linear-gradient(90deg, var(--v-contrast-base) 2px, transparent 2px),
        linear-gradient(var(--v-contrast-base) 1px, transparent 1px),
        linear-gradient(90deg, var(--v-contrast-base) 1px, transparent 1px) !important;
    opacity: 0.155;
}

.__title {
    background-color: var(--v-accent-base) !important;
}

.connection:not(.--forbidden,.--allowed) {
    stroke: var(--v-contrast-base) !important;
}

.error-connection .connection:not(.--forbidden,.--allowed) {
    stroke: var(--v-error-base) !important;
}

.error-interface .__port {
    background-color: var(--v-error-base) !important;
}
</style>

function fromPropertyName(id: string): any {
    throw new Error("Function not implemented.");
}
