import { OutputAdapterData } from "@/data/AdapterData";
import { NodeSchema } from "@/data/NodeSchema";
import { fromOutputInterfaceName, positionOfNode, toOutputInterfaceName } from "@/components/pipeline-designer/util";
import { Adapter } from "./Adapter";

/**
 * OutputAdapter associated with a DetailedNode
 */
export class OutputAdapter extends Adapter {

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
        this.addOption("Case", "TextOption");
    }

    /**
     * Called when the NodeSchema of the associated DetailedNode changes
     * Updates the OutputInterfaces
     * 
     * @param state the new NodeSchema of the associated DetailedNode
     */
    public stateChanged(state: NodeSchema, caseName: string | null): void {
        this.name = `Output: ${caseName ?? 'default'}`
        const adapter = state.outputVariables.find(value => value.case == caseName)!
        const newPropertySet = new Set(Object.keys(adapter.variables));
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
        this.setOptionValue("Case", caseName ?? "");
    }

    /**
     * Gets the serializable Data of this OutputAdapter
     * 
     * @returns the state of this OutputAdapter
     */
    public getData(): OutputAdapterData {
        return {
            id: this.nodeId,
            position: positionOfNode(this),
            case: this.getOptionValue("Case")
        }
    }

}