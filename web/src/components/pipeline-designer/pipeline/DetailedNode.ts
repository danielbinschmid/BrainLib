import { Node } from "@baklavajs/core";
import { Editor } from "@baklavajs/core";
import { InputAdapter } from "./InputAdapter";
import { OutputAdapter } from "./OutputAdapter";
import { positionOfNode } from "@/components/pipeline-designer/util";
import { DetailedNodeData } from "@/data/DetailedNodeData";
import { NodeSchema } from "@/data/NodeSchema";
import { NamedNode } from "./BaseNode";
import { Name } from "./NameRegistry";

/**
 * DetailedNode representing a Node in the detailed Graph
 * Has button to add input adapters, and a schema dropdown
 * Can be renamed, and is connected to InputAdapters and OutputAdapters
 */
export class DetailedNode extends NamedNode {
    /**
     * Editor used to manage manage Adapters
     */
    editor: Editor;

    /**
     * The current schema
     */
    schema?: NodeSchema;

    /**
     * True if this node is a beginNode
     */
    public isBeginNode = false;

    /**
     * True if this node is an endNode
     */
    public isEndNode = false;

    /**
     * Used to control if OutputAdapters can be deleted
     */
    private _isEditOutputAdapter = false;

    /**
     * Used to control if OutputAdapters can be deleted
     */
    public get isEditOutputAdapter(): boolean {
        return this._isEditOutputAdapter;
    }

    /**
     * Creates a new DetailedNode
     * 
     * @param schema the current schema, may be undefined
     * @param editor the editor used to create / remove InputAdapters and OutputAdapters
     * @param name the current name of the node
     * @param updateName function used to update the name of the node
     */
    public constructor(schema: NodeSchema | undefined, editor: Editor, name: Name, updateName: (oldName: Name, newName: string) => Name) {
        super("DetailedNode", name, updateName);
        this.editor = editor;
        this.schema = schema;

        const inputInterface = this.addInputInterface("Input", undefined, undefined, {
            type: "InputAdapter"
        });

        const outputInterface = this.addOutputInterface("Output", {
            type: "OutputAdapter"
        });

        const typeOption = this.addOption("Schema", "SchemaSelectOption", undefined, undefined, {
            schema: schema?.name
        });

        this.addOption("InputButton", "EventButtonOption", undefined, undefined, {
            title: "Add Input Adapter",
            case: "InputAdapter"
        });

    }

    /**
     * Called to add an outputAdapter
     * 
     * @param action provided by the EventButtonOption, ignored
     */
    public onButtonClicked(action: string): void {
        const variableCount = Object.keys(this.schema?.outputVariables ?? {}).length;
        const expectedHeight = variableCount * 30 + 80;
        const existingAdapters = this.findInputAdapters();
        let lowestPos
        if (existingAdapters.length > 0) {
            lowestPos = {
                x: 0,
                y: Number.NEGATIVE_INFINITY
            }
            for (const adapter of existingAdapters) {
                const adapterPos = positionOfNode(adapter);
                if (adapterPos.y > lowestPos.y) {
                    lowestPos = adapterPos;
                }
            }
        } else {
            lowestPos = positionOfNode(this);
            lowestPos.x -= 250;
            lowestPos.y -= expectedHeight;
        }

        const inputAdapter = this.addNodeWithCoordinates(() => new InputAdapter(undefined), lowestPos.x, lowestPos.y + expectedHeight);
        this.editor.addConnection(inputAdapter.getInterface("Node"), this.getInterface("Input"));
        if (this.schema != undefined) {
            inputAdapter.stateChanged(this.schema);
        }
    }

    /**
     * Finds all InputAdapters associated with this DetailedNode
     * 
     * @returns the InputAdatpers associated with this DetailedNode
     */
    private findInputAdapters(): InputAdapter[] {
        const inputAdapters = []
        for (const connection of this.editor?.connections ?? []) {
            if (connection.to.parent == this) {
                inputAdapters.push(connection.from.parent as InputAdapter);
            }
        }
        return inputAdapters;
    }

    /**
     * Finds all OutputAdapters associated with this DetailedNode
     * 
     * @returns the OutputAdapters associated with this DateiledNode
     */
    private findOutputAdapters(): OutputAdapter[] {
        const outputAdapters = []
        for (const connection of this.editor?.connections ?? []) {
            if (connection.from.parent == this) {
                outputAdapters.push(connection.to.parent as OutputAdapter);
            }
        }
        return outputAdapters;
    }

    /**
     * Adds an Node at a specified position
     * Also adds the created Node to the editor
     * 
     * @param nodeConstructor function to create the node
     * @param x the x coordinate where to add the node
     * @param y the y coordinate where to add the node
     * @returns the newly created Node
     */
    private addNodeWithCoordinates<T extends Node>(nodeConstructor: () => T, x: number, y: number): T {
        const node = nodeConstructor();
        this.editor?.addNode(node);

        (node as any).position.x = x;
        (node as any).position.y = y;

        return node;
    } 

    /**
     * Gets the serializable Data for this DetailedNode
     * @returns the state of this DetailedNode
     */
    public getData(): DetailedNodeData {
        return {
            name: this.name,
            schema: this.schema?.name,
            position: positionOfNode(this),
            inputAdapters: this.findInputAdapters().map(adapter => adapter.getData()),
            outputAdapters: this.findOutputAdapters().map(adapter => adapter.getData())
        }
    }

    /**
     * Called when the NodeSchema changes, updates the Adapters
     * 
     * @param schema the new NodeSchema
     */
    public onSchemaChanged(schema?: NodeSchema): void {
        this.schema = schema;
        if (schema) {
            this.createOutputAdapters(schema);
            this.updateInputAdapters(schema);
        }
    }

    /**
     * Creates / deletes / updates OutputAdapters based on a new schema
     * 
     * @param schema the current NodeSchema
     */
    private createOutputAdapters(schema: NodeSchema): void {
        this._isEditOutputAdapter = true;
        const caseCount = schema.cases.length;
        const variableCount = Object.keys(schema.outputVariables).length
        const existingAdapters = this.findOutputAdapters();
        const expectedHeight = variableCount * 30 + 80;
        

        let lowestPos
        if (existingAdapters.length > 0) {
            lowestPos = {
                x: 0,
                y: Number.NEGATIVE_INFINITY
            }
            for (const adapter of existingAdapters) {
                const adapterPos = positionOfNode(adapter);
                if (adapterPos.y > lowestPos.y) {
                    lowestPos = adapterPos;
                }
            }
        } else {
            lowestPos = positionOfNode(this);
            lowestPos.x += 250;
            lowestPos.y -= expectedHeight;
        }

        for (let i = caseCount; i < existingAdapters.length; i++) {
            this.editor?.removeNode(existingAdapters[i])
        }

        const toCreate = existingAdapters.length;
        for (let i = 0; i < caseCount - toCreate; i++) {
            const outputAdapter = this.addNodeWithCoordinates(() => new OutputAdapter(undefined), lowestPos.x, lowestPos.y + (i + 1) * expectedHeight);
            this.editor?.addConnection(this.getInterface("Output"), outputAdapter.getInterface("Node"));
            existingAdapters.push(outputAdapter);
        }

        for (let i = 0; i < caseCount; i++) {
            existingAdapters[i].stateChanged(schema, schema.cases[i]);
        }

        this._isEditOutputAdapter = false;
    }

     /**
     * Updates OutputAdapters based on a new schema
     * 
     * @param schema the current NodeSchema
     */
    public updateInputAdapters(schema: NodeSchema): void {
        for (const inputAdapter of this.findInputAdapters()) {
            inputAdapter.stateChanged(schema);
        }
    }
}
