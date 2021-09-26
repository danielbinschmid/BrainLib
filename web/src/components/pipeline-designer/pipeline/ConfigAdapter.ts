import { fromInterfaceName, positionOfNode, toOutputInterfaceName } from "@/components/pipeline-designer/util";
import { Adapter } from "./Adapter";
import * as api from "@/data/api" ;

/**
 * ConfigAdapter which gives the user the ability to add config parameters to a pipeline
 */
export class ConfigAdapter extends Adapter {

    /**
     * ConfigVariables, displayed as OutputAdapters
     */
    private configVariables: Map<string, api.ConfigParam> = new Map();
    /**
     * Function which can be called to open the sidebar
     * Takes the ConfigVariables as input
     */
    private openSidebar: (variables: api.ConfigParam[]) => any;
    /**
     * Function which can be called to automatically generate 
     */
    private generateConfig: () => any;

    /**
     * Creates a new ConfigAdapter
     * 
     * @param data if existing, the data which contains the ConfigVariables
     * @param openSidebar function to open the sidebar
     * @param generateConfig function to automatically generate a config
     */
    public constructor(data: api.ConfigAdapter | undefined, openSidebar: (variables: api.ConfigParam[]) => any, generateConfig: () => any) {
        super("ConfigAdapter", "Config", data?.id);

        this.openSidebar = openSidebar;
        this.generateConfig = generateConfig;
        this.addOption("SidebarButton", "EventButtonOption", undefined, "ConfigPropertiesOption", {
            title: "Edit variables",
            case: "editVariables"
        });
        this.addOption("GenerateConfigButton", "EventButtonOption", undefined, "ConfigPropertiesOption", {
            title: "Generate config",
            case: "generateVariables"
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
        if (input == "editVariables") {
            this.openSidebar([...this.configVariables.values()]);
        } else {
            this.generateConfig();
        }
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
        const oldPropertySet = new Set<string>([...this.configVariables.keys()].map(name => this.toOutputInterfaceName(name)));
        this.configVariables = state.reduce((map, variable) => {
            return map.set(variable.identifier, variable);
        }, new Map<string, api.ConfigParam>());

        const newPropertySet = new Set<string>(state.map(variable => this.toOutputInterfaceName(variable.identifier)));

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
            variables: [...this.configVariables.values()]
        };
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
        return toOutputInterfaceName(this.configVariables.get(name)!);
    }

}