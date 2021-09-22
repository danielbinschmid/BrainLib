import { fromOutputInterfaceName, positionOfNode, toOutputInterfaceName } from "@/components/pipeline-designer/util";
import { Adapter } from "./Adapter";
import * as api from "@/data/api" ;

/**
 * ConfigAdapter which gives the user the ability to add config parameters to a pipeline
 */
export class ConfigAdapter extends Adapter {

    /**
     * ConfigVariables, displayed as OutputAdapters
     */
    private configVariables: api.ConfigParam[] = [];
    /**
     * Function which can be called to open the sidebar
     * Takes the ConfigVariables as input
     */
    private openSidebar: (variables: api.ConfigParam[]) => any;

    /**
     * Creates a new ConfigAdapter
     * 
     * @param data if existing, the data which contains the ConfigVariables
     * @param openSidebar function to open the sidebar
     */
    public constructor(data: api.ConfigAdapter | undefined, openSidebar: (variables: api.ConfigParam[]) => any) {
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

    /**
     * Called when the edit config button is clicked
     * @param input provided by EventButtonOption, ignored
     */
    onButtonClicked(input: string): void {
        this.openSidebar(this.configVariables);
    }

    /**
     * Called when the config variables change with new ConfigVariables
     * Also calls stateChanged
     * 
     * @param variables the new ConfigVariables
     */
    public onConfigVariablesChanged(variables: api.ConfigParam[]): void {
        this.stateChanged(variables);
    }

    /**
     * Called when the configVariables change
     * Updates the OutputInterfaces based on the new config variables
     * Also updates this.configVariables
     * 
     * @param state the new ConfigVariables
     */
    public stateChanged(state: api.ConfigParam[]): void {
        const newPropertySet = new Set<string>(state.map(variable => variable.identifier));
        const oldPropertySet = new Set<string>(this.configVariables.map(variable => variable.identifier));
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
        this.configVariables = state;
    }

    /**
     * Creates a new ConfigAdapterData which defines this ConfigAdapter
     * 
     * @returns the state of this ConfigAdapter
     */
    public getData(): api.ConfigAdapter {
        return {
            id: this.nodeId,
            position: positionOfNode(this),
            variables: this.configVariables
        };
    }

}