import { ConfigAdapterData, ConfigVariables } from "@/data/AdapterData";
import { fromOutputInterfaceName, positionOfNode, toOutputInterfaceName } from "@/components/pipeline-designer/util";
import { BaseNode } from "./BaseNode";
import { Adapter } from "./Adapter";

export class ConfigAdapter extends Adapter {

    private configVariables: ConfigVariables = {};
    private openSidebar: (variables: ConfigVariables) => any;

    constructor(data: ConfigAdapterData | undefined, openSidebar: (variables: ConfigVariables) => any) {
        super("ConfigAdapter", "Config", data?.id);

        this.openSidebar = openSidebar;
        this.addOption("SidebarButton", "EventButtonOption", undefined, "ConfigPropertiesOption", {
            title: "Edit variables",
            case: "editVariables"
        });
        if (data != undefined) {
            this.stateChanged(data.variables);
        }
    }

    onButtonClicked(input: string): void {
        this.openSidebar(this.configVariables);
    }

    public onConfigVariablesChanged(variables: ConfigVariables): void {
        this.stateChanged(variables);
    }

    public stateChanged(state: ConfigVariables): void {
        const newPropertySet = new Set(Object.keys(state));
        const oldPropertySet = new Set<string>(Object.keys(this.configVariables));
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
        this.configVariables = state
    }

    public getData(): ConfigAdapterData {
        return {
            id: this.nodeId,
            position: positionOfNode(this),
            variables: this.configVariables
        };
    }

}