import { Node } from "@baklavajs/core";
import { Editor } from "@baklavajs/core";
import { InputAdapter } from "./InputAdapter";
import { OutputAdapter } from "./OutputAdapter";
import { nodeInterfaceName, positionOfNode } from "@/components/pipeline-designer/util";
import { NamedNode } from "./BaseNode";
import { Name } from "./NameRegistry";
import * as api from "@/data/api" ;

/**
 * DetailedNode representing a Node in the detailed Graph
 * Has button to add input adapters, and a schema dropdown
 * Can be renamed, and is connected to InputAdapters and OutputAdapters
 */
export class DetailedNode extends NamedNode {
    /**
     * Checks if this Node can be removed
     */
    public get canBeRemoved(): boolean {
        return !this.isBeginNode && !this.isEndNode;
    }

    /**
     * Editor used to manage manage Adapters
     */
    editor: Editor;

    /**
     * The current schema
     */
    schema?: api.NodeSchema;

    /**
     * True if this node is a beginNode
     */
    public _isBeginNode = false;

    public get isBeginNode(): boolean {
        return this._isBeginNode;
    }

    public set isBeginNode(value: boolean) {
        const oldValue = this._isBeginNode;
        this._isBeginNode = value;
        if (oldValue != this._isBeginNode && this.schema != undefined) {
            this.updateInputAdapters(this.schema);
        }
    }

    /**
     * True if this node is an endNode
     */
    public _isEndNode = false;

    public get isEndNode(): boolean {
        return this._isEndNode;
    }

    public set isEndNode(value: boolean) {
        const oldValue = this._isEndNode;
        this._isEndNode = value;
        if (oldValue != this._isEndNode && this.schema != undefined) {
            this.createOutputAdapters(this.schema);
        }
    }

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
     * Used to create / remove the add button if necessary
     */
    private hasAddButton = false;

    /**
     * Creates a new DetailedNode
     * 
     * @param schema the current schema, may be undefined
     * @param editor the editor used to create / remove InputAdapters and OutputAdapters
     * @param name the current name of the node
     * @param updateName function used to update the name of the node
     */
    public constructor(schema: api.NodeSchema | undefined, editor: Editor, name: Name, updateName: (oldName: Name, newName: string) => Name) {
        super("DetailedNode", name, updateName);
        this.editor = editor;
        this.schema = schema;

        this.addInputInterface("Input", undefined, undefined, {
            type: "InputAdapter"
        });

        this.addOutputInterface("Output", {
            type: "OutputAdapter"
        });

        this.addOption("Schema", "SchemaSelectOption", undefined, undefined, {
            schema: schema?.id
        });

    }

    /**
     * Called to add an outputAdapter
     * 
     * @param action provided by the EventButtonOption, ignored
     */
    public onButtonClicked(action: string): void {
        if (this.schema?.inputVariables?.length ?? 0 > 0) {
            this.addInputAdapter();
        }
    }

    /** 
     * Adds an InputAdapter
     */
    private addInputAdapter(): void {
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
        this.editor.addConnection(inputAdapter.getInterface(nodeInterfaceName), this.getInterface("Input"));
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
    public getData(): api.Node {
        return {
            id: this.name,
            nodeSchemaID: this.schema?.id ?? "",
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
    public onSchemaChanged(schema?: api.NodeSchema): void {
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
    private createOutputAdapters(schema: api.NodeSchema): void {
        this._isEditOutputAdapter = true;
        const caseCount = this.isEndNode ? 0 : schema.outputVariables.length;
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
            this.editor?.addConnection(this.getInterface("Output"), outputAdapter.getInterface(nodeInterfaceName));
            existingAdapters.push(outputAdapter);
        }

        for (let i = 0; i < caseCount; i++) {
            existingAdapters[i].stateChanged(schema, schema.outputVariables[i].case ?? null);
        }

        this._isEditOutputAdapter = false;
    }

    private updateAddButton(): void {
        const showButton = this.schema != undefined && this.schema.inputVariables.length > 0 && !this.isBeginNode;
        if (this.hasAddButton != showButton) {
            if  (this.hasAddButton) {
                this.removeOption("InputButton");
            } else {
                this.addOption("InputButton", "EventButtonOption", undefined, undefined, {
                    title: "Add Input Adapter",
                    case: "InputAdapter"
                });
            }
            this.hasAddButton = showButton;
        }
    }

     /**
     * Updates OutputAdapters based on a new schema
     * 
     * @param schema the current NodeSchema
     */
    public updateInputAdapters(schema: api.NodeSchema): void {
        this.updateAddButton();
        if (schema.inputVariables.length > 0 && !this.isBeginNode) {
            const inputAdapters = this.findInputAdapters();
            for (const inputAdapter of inputAdapters) {
                inputAdapter.stateChanged(schema);
            }
            if (inputAdapters.length == 0) {
                this.addInputAdapter();
            }
        } else {
            for (const inputAdapter of this.findInputAdapters()) {
                this.editor?.removeNode(inputAdapter);
            }
        }
    }
}
