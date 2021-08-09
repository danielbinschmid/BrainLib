<template>
    <div style="width: 100%; height: 100%; position: relative">
        <v-btn 
            style="position: absolute; z-index: 1"
            class="ml-3 mt-3"
            icon
            large
            v-if="isDetailedMode"
            @click="showMeta()"
        >
            <v-icon>
                mdi-arrow-left
            </v-icon>
        </v-btn>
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
        >
            <config-properties-option
                class="mt-3"
                :variables="configVariables"
                @variablesChanged="onConfigVariablesChanged"
            />
        </v-navigation-drawer>
    </div>
</template>

<script lang="ts">
import { Component, Prop, ProvideReactive, Vue, Watch } from "vue-property-decorator";
import { Editor } from "@baklavajs/core";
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
import { MetaNodeData } from "@/data/MetaNodeData";
import { MetaPipelineData } from "@/data/MetaPipelineData";
import ConnectionWrapper from "./components/connection/ConnectionWrapper.vue";
import NodeView from "./components/node/Node.vue";
import ContextMenu from "./components/contextmenu/ContextMenu.vue";
import { ConnectionType } from "@/data/ConnectionData";
import PipelineEditorView, { PipelineDesignerMode } from "./components/PipelineEditor";
import { NameRegistry, nameToString } from "./pipeline/NameRegistry";
import { MetaNode } from "./pipeline/MetaNode";
import { DetailedNodeData } from "@/data/DetailedNodeData";
import { ConfigAdapterData, ConfigVariables } from "@/data/AdapterData";
import { positionOfNode, getNodeSchema, partition, fromOutputInterfaceName, toOutputInterfaceName, fromInputInterfaceName, toInputInterfaceName, getKeyByValue } from "./util";
import { PipelineValidationError } from "@/data/PipelineValidationError";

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
    private pipeline?: MetaPipelineData;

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
    private sidebarActive: boolean = false;
    /**
     * List of ConfigVariable displayed in the sidebar
     */
    private configVariables: ConfigVariables | null = null;

    /**
     * Map with all MetaNodes, represents the current state of the MetaPipeline
     * and should therefore be updated to save changes
     * key is the id of the node, value the data used to create the MetaNode
     */
    private metaNodes: Map<string, MetaNodeData> = new Map();

    /**
     * Injects the type of the Connections into the ConnectionWrapper
     */
    @ProvideReactive()
    connectionConnectionTypes: Map<string, ConnectionType> = new Map();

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
    pipelineValidationError!: PipelineValidationError | null;

    /**
     * Called after this component has been created
     * Creates and initalized all Graph editor related classes
     * Also adds listeners which listen for new or removed nodes,
     * and also handle which nodes / connections can be removed
     */
    private created() {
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
                    if ((node == this.beginNode || node == this.endNode) && this.isDetailedMode) {
                        return false;
                    }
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
                    return !this.isDetailedMode;
                }
                case "ConfigAdapter": {
                    return !this.isDetailedMode;
                }
                case "MetaNode": {
                    return true;
                }
                default: {
                    throw new Error("unknown node type");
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
    public async loadMetaPipeline(pipeline: MetaPipelineData): Promise<void> {
        this.pipeline = pipeline;
        this.nameRegistry = new NameRegistry();
        for (const metaNodeData of pipeline.metaNodes) {
            this.nameRegistry.updateName(undefined, metaNodeData.name, true);
            for (const nodeData of metaNodeData.nodes) {
                this.nameRegistry.updateName(undefined, nodeData.name, true);
            }
        }
        await this.loadMetaView();
    }

    /**
     * Exports the current MetaPipeline
     * 
     * @returns the current MetaPipeline, undefined if no MetaPipeline has been loaded
     */
    public getMetaPipeline(): MetaPipelineData | undefined {
        if (this.pipeline == undefined) {
            return undefined;
        } else {
            this.updateData();
            return this.pipeline;
        }
    }

    /**
     * Helper function to add a Node at a specific position
     * 
     * @param node the Node to add
     * @param position the position on the canvas where to add the Node
     */
    private addNodeAtPos(node: Node, position: {x: number, y: number}): void {
        this.editor.addNode(node);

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
    private getMetaNodeData(): MetaNodeData {
        if (this.pipelineDesignerMode != PipelineDesignerMode.DETAILED) {
            throw new Error("designer is not in detailed mode");
        }

        return {
            name: this.metaNodes.get(this.metaNode!)!.name,
            nodes: this.editor.nodes.filter(node => node.type == "DetailedNode").map(node => (node as DetailedNode).getData()),
            connections: this.editor.connections
                .filter(connection => connection.from.parent.type != "DetailedNode" && connection.to.parent.type != "DetailedNode")
                .map(connection => ({
                    outputProperty: {
                        adapterID: (connection.from.parent as OutputAdapter).nodeId,
                        name: fromOutputInterfaceName(getKeyByValue(connection.from.parent.interfaces, connection.from)!),
                    },
                    inputProperty: {
                        adapterID: (connection.to.parent as InputAdapter).nodeId,
                        name: fromInputInterfaceName(getKeyByValue(connection.to.parent.interfaces, connection.to)!),
                    },
                    connectionType: this.connectionConnectionTypes.get(connection.id)!
                })),
            beginNode: this.beginNode!.name,
            endNode: this.endNode!.name,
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
    }

    /**
     * Updates the data of this component based on changes on the currently
     * loaded pipeline part
     * If this component is in META mode, all names and connections of (and new/delted)
     * MetaNodes are updated. If this component is in DETAILED mode, the whole data 
     * for the currently loaded MetaNode is replaced
     */
    private updateData(): void {
        if (this.pipelineDesignerMode == PipelineDesignerMode.META) {
            this.pipeline = {
                metaNodes: this.editor.nodes.map(metaNode => {
                    const data = this.metaNodes.get(metaNode.id)!;
                    data.name = metaNode.name;
                    data.position = positionOfNode(metaNode);
                    return data;
                }),
                connections: this.editor.connections
                    .map(connection => ({
                        outputProperty: {
                            adapterID: connection.from.parent.name,
                            name: fromOutputInterfaceName(getKeyByValue(connection.from.parent.interfaces, connection.from)!),
                        },
                        inputProperty: {
                            adapterID: connection.to.parent.name,
                            name: fromInputInterfaceName(getKeyByValue(connection.to.parent.interfaces, connection.to)!),
                        },
                        connectionType: this.connectionConnectionTypes.get(connection.id)!
                    }))
            };
        } else {
            const data = this.getMetaNodeData();
            if (this.metaNode != undefined && this.pipeline != undefined) {
                this.metaNodes.set(this.metaNode, data);
                this.pipeline.metaNodes = [...this.metaNodes.values()];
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
    private async loadDetailedView(data: MetaNodeData): Promise<void> {
        this.pipelineDesignerMode = PipelineDesignerMode.DETAILED;
        this.clearNodes();

        const inputAdapterLookup: Map<string, InputAdapter> = new Map();
        const outputAdapterLookup: Map<string, OutputAdapter | ConfigAdapter> = new Map();

        for (const nodeData of data.nodes) {
            const node = new DetailedNode(
                nodeData.schema != undefined ? await getNodeSchema(nodeData.schema) : undefined, 
                this.editor,
                this.nameRegistry.updateName(undefined, nodeData.name, true),
                this.nameRegistry.updateName.bind(this.nameRegistry)
            );
            this.addNodeAtPos(node, nodeData.position);
            if (nodeData.name == data.beginNode) {
                this.beginNode = node;
                node.isBeginNode = true;
            }
            if (nodeData.name == data.endNode) {
                this.endNode = node;
                node.isEndNode = true;
            }

            for (const inputAdapterData of nodeData.inputAdapters) {
                const inputAdapter = new InputAdapter(inputAdapterData.id);
                this.addNodeAtPos(inputAdapter, inputAdapterData.position);
                inputAdapterLookup.set(inputAdapterData.id, inputAdapter);
                this.editor.addConnection(inputAdapter.getInterface("Node"), node.getInterface("Input"));
            }

            for (const outputAdapterData of nodeData.outputAdapters) {
                const outputAdapter = new OutputAdapter(outputAdapterData.id);
                this.addNodeAtPos(outputAdapter, outputAdapterData.position);
                outputAdapterLookup.set(outputAdapterData.id, outputAdapter);
                outputAdapter.setOptionValue("Case", outputAdapterData.case);
                this.editor.addConnection(node.getInterface("Output"), outputAdapter.getInterface("Node"));
            }

            node.onSchemaChanged(node.schema);
        }

        const configAdapter = new ConfigAdapter(data.configAdapter, this.showSidebar.bind(this));
        this.addNodeAtPos(configAdapter, data.configAdapter.position);
        this.configAdapter = configAdapter;
        outputAdapterLookup.set(data.configAdapter.id, configAdapter);

        for (const connectionData of data.connections) {
            const connection = this.editor.addConnection(
                outputAdapterLookup.get(connectionData.outputProperty.adapterID)!.getInterface(toOutputInterfaceName(connectionData.outputProperty.name)),
                inputAdapterLookup.get(connectionData.inputProperty.adapterID)!.getInterface(toInputInterfaceName(connectionData.inputProperty.name))
            );
            if (connection != undefined) {
                this.connectionConnectionTypes.set(connection.id, connectionData.connectionType);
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
                const inputSchemaName = metaNodeData.nodes.find(node => node.name == metaNodeData.beginNode)?.schema;
                const inputSchema = inputSchemaName != undefined ? await getNodeSchema(inputSchemaName) : undefined;
                const outputSchemaName = metaNodeData.nodes.find(node => node.name == metaNodeData.endNode)?.schema;
                const outputSchema = outputSchemaName != undefined ? await getNodeSchema(outputSchemaName) : undefined;
                const metaNode = new MetaNode(
                    inputSchema,
                    outputSchema,
                    this.nameRegistry.updateName(undefined, metaNodeData.name, true),
                    this.nameRegistry.updateName.bind(this.nameRegistry),
                    this.showDetails.bind(this)
                );
                this.metaNodes.set(metaNode.id, metaNodeData);
                metaNodeLookup.set(metaNodeData.name, metaNode);
                this.addNodeAtPos(metaNode, metaNodeData.position);
            }

            for (const connectionData of this.pipeline.connections) {
                const connection = this.editor.addConnection(
                    metaNodeLookup.get(connectionData.outputProperty.adapterID)!.getInterface(toOutputInterfaceName(connectionData.outputProperty.name)),
                    metaNodeLookup.get(connectionData.inputProperty.adapterID)!.getInterface(toInputInterfaceName(connectionData.inputProperty.name))
                );
            }
        }
    }

    /**
     * Creatse a new DetailedNode with the name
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
        const beginNodeData: DetailedNodeData = {
            name: nameToString(this.nameRegistry.updateName(undefined, "Node")),
            position: {
                x: 200,
                y: 200
            },
            inputAdapters: [],
            outputAdapters: []
        };
        const endNodeData: DetailedNodeData = {
            name: nameToString(this.nameRegistry.updateName(undefined, "Node")),
            position: {
                x: 800,
                y: 200
            },
            inputAdapters: [],
            outputAdapters: []
        };
        const configData: ConfigAdapterData = {
            variables: {},
            position: {
                x: 200,
                y: 400
            },
            id: nameToString(name) + "_config"
        };
        const data: MetaNodeData = {
            name: nameToString(name),
            nodes: [beginNodeData, endNodeData],
            connections: [],
            beginNode: beginNodeData.name,
            endNode: endNodeData.name,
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
    public showSidebar(variables: ConfigVariables): void {
        this.configVariables = variables;
        this.sidebarActive = true;
    }

    /**
     * Called whenever the ConfigVariables in the sidebar change
     * calls onConfigVariablesChanged on the affected ConfigAdapter
     * 
     * @param variables the new ConfigVariables
     */
    private onConfigVariablesChanged(variables: ConfigVariables): void {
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
            const affectedInputProperties = partition(this.pipelineValidationError.affectedInputProperties, property => property.adapterID);
            const affectedOutputProperties = partition(this.pipelineValidationError.affectedOutputProperties, property => property.adapterID);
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
                    inputAdapter.errorInputInterfaces = new Set(affectedInputProperties.get(inputAdapter.nodeId)?.map(data => toInputInterfaceName(data.name)) ?? []);
                }
                const affectedOutputAdapters = new Set(this.pipelineValidationError.affectedOutputAdapters);
                for (const outputAdapter of this.outputAdapters.values()) {
                    (outputAdapter as any).customClasses = affectedOutputAdapters.has(outputAdapter.nodeId) ? "error-node" : "";
                    outputAdapter.errorOutputInterfaces = new Set(affectedOutputProperties.get(outputAdapter.nodeId)?.map(data => toOutputInterfaceName(data.name)) ?? []);
                }
                const affectedConfigAdapters = new Set(this.pipelineValidationError.affectedConfigAdapters);
                (this.configAdapter as any).customClasses = affectedConfigAdapters.has(this.configAdapter?.nodeId!) ? "error-node" : "";
                this.configAdapter!.errorOutputInterfaces = new Set(affectedOutputProperties.get(this.configAdapter!.nodeId)?.map(data => toOutputInterfaceName(data.name)) ?? []);
            } else {
                const affectedMetaNodes = new Set(this.pipelineValidationError.affectedMetaNodes);
                for (const node of this.editor.nodes) {
                    if (node.type == "MetaNode") {
                        const metaNodeData = this.metaNodes.get(node.id)!;
                        (node as any).customClasses = affectedMetaNodes.has((node as MetaNode).name) ? "error-node" : "";
                        const inputAdapterId = metaNodeData.nodes.find(node => node.name == metaNodeData.beginNode)!.inputAdapters[0].id;
                        const outputAdapterId = metaNodeData.nodes.find(node => node.name == metaNodeData.endNode)!.outputAdapters[0].id;
                        (node as MetaNode).errorInputInterfaces = new Set(affectedInputProperties.get(inputAdapterId)?.map(data => toInputInterfaceName(data.name)) ?? []);
                        (node as MetaNode).errorOutputInterfaces = new Set(affectedOutputProperties.get(outputAdapterId)?.map(data => toOutputInterfaceName(data.name)) ?? []);
                    }
                }
            }
        } else {
            for (const node of this.editor.nodes) {
                (node as any).customClasses = "";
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
                for (const errorConnection of this.pipelineValidationError.affectedConnections) {
                    if (
                        connection.to.parent.id == errorConnection.inputProperty.adapterID
                        && connection.from.parent.id == errorConnection.outputProperty.adapterID
                        && fromInputInterfaceName(getKeyByValue(connection.to.parent.interfaces, connection.to)!) == errorConnection.inputProperty.name
                        && fromOutputInterfaceName(getKeyByValue(connection.from.parent.interfaces, connection.from)!) == errorConnection.outputProperty.name
                    ) {
                        errorConnections.add(connection.id);
                    }
                }
            }
        }
        this.errorConnections = errorConnections;
    }
}

</script>

<style>
body {
    margin: 0;
}
html {
    overflow: hidden !important;
}

.titlebar {
    height: 50px;
    background: var(--v-secondary-base);
    display:flex;
    align-items:center;
    padding-left: 10px;
}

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
