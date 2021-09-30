import {  NamedNode } from "./BaseNode";
import { Name } from "./NameRegistry";
import { toInputInterfaceName, toOutputInterfaceName } from "../util";
import * as api from "@/data/api"

/**
 * MetaNode used in the MetaGraph
 * Has InputInterfaces and OutputInterfaces based on the NodeSchema
 * of the beginNode and endNode
 */
export class MetaNode extends NamedNode {

    /**
     * More width because often two columns
     */
    public width = 350;

    /**
     * Checks if this Node can be removed
     */
    public get canBeRemoved(): boolean {
        return true;
    }

    /**
     * Function used to switch to the detail view
     */
    private showDetails: (id: string) => any;

    /**
     * Lookup for input variables
     */
    private inputVariableLookup: Map<string, api.Variable>;

    /**
     * Lookup for output variables
     */
     private outputVariableLookup: Map<string, api.Variable>;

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
        inputSchema: api.NodeSchema | undefined, 
        outputSchema: api.NodeSchema | undefined, 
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
        this.inputVariableLookup = (inputSchema?.inputVariables ?? []).reduce((map, variable) => {
            return map.set(variable.identifier, variable);
        }, new Map<string, api.Variable>());
        if (outputSchema != undefined && outputSchema.outputVariables.length > 0) {
            this.outputVariableLookup = (outputSchema.outputVariables[0].variables ?? []).reduce((map, variable) => {
                return map.set(variable.identifier, variable);
            }, new Map<string, api.Variable>());
        } else {
            this.outputVariableLookup = new Map();
        }
        
        this.initAdapters(inputSchema, outputSchema);
    }

    /**
     * Initializes the InputInterfaces and OutputInterfaces of this MetaNode
     * 
     * @param inputSchema schema of the InputNode, may be undefined
     * @param outputSchema schema of the OutputNode, may be undefined
     */
    private initAdapters(inputSchema?: api.NodeSchema, outputSchema?: api.NodeSchema): void {
        if (inputSchema != undefined) {
            const inputPropertySet = new Set(inputSchema.inputVariables.map(variable => variable.identifier));
            for (const newProperty of inputPropertySet) {
                this.addInputInterface(this.toInputInterfaceName(newProperty), undefined, undefined, {
                    type: "Property"
                });
            }
        }
        if (outputSchema != undefined && outputSchema.outputVariables.length > 0) {
            const outputPropertySet = new Set(outputSchema.outputVariables[0].variables?.map(variable => variable.identifier));
            for (const newProperty of outputPropertySet) {
                this.addOutputInterface(this.toOutputInterfaceName(newProperty), {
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

    /**
     * Converts a name in an input interface name
     * Input interface have a trailing space character
     * to safely distinguish them from output interfaces
     * 
     * @param name the name of the variable
     * @returns name with a trailing space character
     */
    public toInputInterfaceName(name: string): string {
        return toInputInterfaceName(this.inputVariableLookup.get(name)!);
    }

    /**
     * Converts a name in an output interface name
     * Output interface have a leading space character
     * to safely distinguish them from input interfaces
     * 
     * @param name the name of the variable
     * @returns name with a leading space character
     */
    public toOutputInterfaceName(name: string): string {
        return toOutputInterfaceName(this.outputVariableLookup.get(name)!);
    }

}