import { InputAdapterData } from "@/data/AdapterData";
import { NodeSchema } from "@/data/NodeSchema";
import { fromInputInterfaceName, positionOfNode, toInputInterfaceName } from "@/components/pipeline-designer/util";
import { Adapter } from "./Adapter";

export class InputAdapter extends Adapter {

    constructor(nodeId: string | undefined) {
        super("InputAdapter", "Input", nodeId);
        this.addOutputInterface("Node", {
            type: "InputAdapter"
        });
    }

    public stateChanged(state: NodeSchema): void {
        const newPropertySet = new Set(Object.keys(state.inputVariables));
        const oldPropertySet = new Set<string>()
        for (const adapter in this.inputInterfaces) {
            oldPropertySet.add(fromInputInterfaceName(adapter));
        }
        for (const oldProperty of oldPropertySet) {
            if (!newPropertySet.has(oldProperty)) {
                this.removeInterface(toInputInterfaceName(oldProperty));
            }
        }
        for (const newProperty of newPropertySet) {
            if (!oldPropertySet.has(newProperty)) {
                this.addInputInterface(toInputInterfaceName(newProperty), undefined, undefined, {
                    type: "Property"
                });
            }
        }
    }

    public getData(): InputAdapterData {
        return {
            id: this.nodeId,
            position: positionOfNode(this)
        }
    }
}