import { fromInterfaceName, nodeInterfaceName, positionOfNode, toInputInterfaceName } from "@/components/pipeline-designer/util";
import { Adapter } from "./Adapter";
import * as api from "@/data/api" ;

/**
 * InputAdapter associated with a DetailedNode
 */
export class InputAdapter extends Adapter {

    /**
     * Current NodeSchema
     */
    public schema?: api.NodeSchema;

    /**
     * Checks if this Node can be removed
     */
    public get canBeRemoved(): boolean {
        return true;
    }

    /**
     * Lookup for input variables
     */
    private inputVariableLookup: Map<string, api.Variable> = new Map();

    /**
     * Creates a new InputAdapter
     * 
     * @param nodeId the override id
     */
    public constructor(nodeId: string | undefined) {
        super("InputAdapter", "Input", nodeId);
        this.addOutputInterface(nodeInterfaceName, {
            type: "InputAdapter"
        });
    }

    /**
     * Called when the NodeSchema of the associated DetailedNode changes
     * Updates the InputInterfaces
     * 
     * @param state the new NodeSchema of the associated DetailedNode
     */
    public stateChanged(state: api.NodeSchema): void {
        this.schema = state;
        const oldPropertySet = new Set<string>(Object.keys(this.inputInterfaces));
        this.inputVariableLookup = state.inputVariables.reduce((map, variable) => {
            return map.set(variable.identifier, variable);
        }, new Map<string, api.Variable>());

        const newPropertySet = new Set(state.inputVariables.map(variable => this.toInputInterfaceName(variable.identifier)));

        for (const oldProperty of oldPropertySet) {
            if (!newPropertySet.has(oldProperty)) {
                this.removeInterface(oldProperty);
            }
        }

        for (const newProperty of newPropertySet) {
            if (!oldPropertySet.has(newProperty)) {
                this.addInputInterface(newProperty, undefined, undefined, {
                    type: "Property"
                });
            }
        }
    }

    /**
     * Gets the serializable Data of this InputAdapter
     * 
     * @returns the state of this InputAdapter
     */
    public getData(): api.InputAdapter {
        return {
            id: this.nodeId,
            position: positionOfNode(this)
        }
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
}