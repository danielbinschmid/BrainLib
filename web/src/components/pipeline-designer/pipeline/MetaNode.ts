import { NodeSchema } from "@/data/NodeSchema";
import {  NamedNode } from "./BaseNode";
import { Name } from "./NameRegistry";
import { toInputInterfaceName, toOutputInterfaceName } from "../util";

/**
 * MetaNode used in the MetaGraph
 * Has InputInterfaces and OutputInterfaces based on the NodeSchema
 * of the beginNode and endNode
 */
export class MetaNode extends NamedNode {

    /**
     * Function used to switch to the detail view
     */
    private showDetails: (id: string) => any;

    /**
     * Creates a new MetaNode
     * 
     * @param inputSchema the schema of the beginNode
     * @param outputSchema the schema of the endNode
     * @param name the current name
     * @param updateName function used to update the name
     * @param showDetails function used to switch to the detail view
     */
    public constructor(
        inputSchema: NodeSchema | undefined, 
        outputSchema: NodeSchema | undefined, 
        name: Name, 
        updateName: (oldName: Name, newName: string) => Name,
        showDetails: (id: string) => any
    ) {
        super("MetaNode", name, updateName);
        this.showDetails = showDetails;
        this.addOption("InputButton", "EventButtonOption", undefined, undefined, {
            title: "Show Details",
            case: "Detail"
        });
        this.initAdapters(inputSchema, outputSchema);
    }

    /**
     * Initializes the InputInterfaces and OutputInterfaces of this MetaNode
     * 
     * @param inputSchema schema of the InputNode, may be undefined
     * @param outputSchema schema of the OutputNode, may be undefined
     */
    private initAdapters(inputSchema?: NodeSchema, outputSchema?: NodeSchema): void {
        if (inputSchema != undefined) {
            const inputPropertySet = new Set(Object.keys(inputSchema.inputVariables));
            for (const newProperty of inputPropertySet) {
                this.addInputInterface(toInputInterfaceName(newProperty), undefined, undefined, {
                    type: "Property"
                });
            }
        }
        if (outputSchema != undefined) {
            const outputPropertySet = new Set(Object.keys(outputSchema.outputVariables[0].variables));
            for (const newProperty of outputPropertySet) {
                this.addOutputInterface(toOutputInterfaceName(newProperty), {
                    type: "Property"
                });
            }
        }
    }

    /**
     * Called to show the detail view
     * 
     * @param action provided by EventButtonOption, ignored
     */
    public onButtonClicked(action: string): void {
        this.showDetails(this.id);
    }

}