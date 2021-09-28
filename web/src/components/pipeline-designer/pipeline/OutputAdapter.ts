import { fromInterfaceName, nodeInterfaceName, positionOfNode, toOutputInterfaceName } from "@/components/pipeline-designer/util";
import { Adapter } from "./Adapter";
import * as api from "@/data/api" ;

/**
 * OutputAdapter associated with a DetailedNode
 */
export class OutputAdapter extends Adapter {

    /**
     * The case of the OutputAdapter
     */
    public case: string | null = null;

    /**
     * Lookup for output variables
     */
    private outputVariableLookup: Map<string, api.Variable> = new Map();

    /**
     * Creates a new OutputAdapter
     * 
     * @param nodeId the override id
     */
    public constructor(nodeId: string | undefined) {
        super("OutputAdapter", "Output", nodeId);
        this.addInputInterface(nodeInterfaceName, undefined, undefined, {
            type: "OutputAdapter"
        });
    }

    /**
     * Called when the NodeSchema of the associated DetailedNode changes
     * Updates the OutputInterfaces
     * 
     * @param state the new NodeSchema of the associated DetailedNode
     */
    public stateChanged(state: api.NodeSchema, caseName: string | null): void {
        this.name = `Output: ${caseName ?? 'default'}`
        const adapter = state.outputVariables.find(value => value.case == caseName)!
        const oldPropertySet = new Set<string>(Object.keys(this.outputInterfaces));

        this.outputVariableLookup = (adapter.variables ?? []).reduce((map, variable) => {
            return map.set(variable.identifier, variable);
        }, new Map<string, api.Variable>());
        const newPropertySet = new Set((adapter.variables ?? []).map(variable => this.toOutputInterfaceName(variable.identifier)));
        for (const oldProperty of oldPropertySet) {
            if (!newPropertySet.has(oldProperty)) {
                this.removeInterface(oldProperty);
            }
        }

        for (const newProperty of newPropertySet) {
            if (!oldPropertySet.has(newProperty)) {
                this.addOutputInterface(newProperty, {
                    type: "Property"
                });
            }
        }
        this.case = caseName ?? null;
    }

    /**
     * Gets the serializable Data of this OutputAdapter
     * 
     * @returns the state of this OutputAdapter
     */
    public getData(): api.OutputAdapter {
        return {
            id: this.nodeId,
            position: positionOfNode(this),
            case: this.case
        }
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