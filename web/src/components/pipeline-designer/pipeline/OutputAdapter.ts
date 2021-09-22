import { fromOutputInterfaceName, positionOfNode, toOutputInterfaceName } from "@/components/pipeline-designer/util";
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
     * Creates a new OutputAdapter
     * 
     * @param nodeId the override id
     */
    public constructor(nodeId: string | undefined) {
        super("OutputAdapter", "Output", nodeId);
        this.addInputInterface("Node", undefined, undefined, {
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
        const newPropertySet = new Set((adapter.variables ?? []).map(variable => variable.identifier))
        const oldPropertySet = new Set<string>()
        for (const adapter in this.outputInterfaces) {
            oldPropertySet.add(fromOutputInterfaceName(adapter));
        }
        for (const oldProperty of oldPropertySet) {
            if (!newPropertySet.has(oldProperty)) {
                this.removeInterface(toOutputInterfaceName(oldProperty));
            }
        }
        for (const newProperty of newPropertySet) {
            if (!oldPropertySet.has(newProperty)) {
                this.addOutputInterface(toOutputInterfaceName(newProperty), {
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

}