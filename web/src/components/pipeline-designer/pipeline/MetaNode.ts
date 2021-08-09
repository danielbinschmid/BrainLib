import { NodeSchema } from "@/data/NodeSchema";
import {  NamedNode } from "./BaseNode";
import { Name } from "./NameRegistry";
import { toInputInterfaceName, toOutputInterfaceName } from "../util";

export class MetaNode extends NamedNode {

    private showDetails: (id: string) => any;

    constructor(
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

    public onButtonClicked(action: string): void {
        this.showDetails(this.id);
    }

}