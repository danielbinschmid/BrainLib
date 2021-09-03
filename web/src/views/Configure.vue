<template>
    <v-container class="main-container">
        <div v-if="!detailled_view">
            <pipeline-config-overview 
            :no_configs="no_configs"
            :meta_node_ids="meta_node_ids"
            :configurations_per_config="configurations_per_config"
            :param_value_info="param_values_info"
            :view_width="view_width"
            @meta_node_card_clicked="onMetaNodeCardClicked"
            @add_config="addNewDefaultConfig"
            @insert="insertConfig"
            @copy="copyConfig"
            @remove="removeConfig"/>
        </div>
        <div v-if="detailled_view">
            <detailed-config-view 
            :configurations_per_config="configurations_per_config"
            :no_configs="no_configs"
            :meta_node_id="current_meta_node_id"
            :meta_node_index="current_meta_node_index"
            :param_ids="param_value_ids[current_meta_node_index]"
            :param_types="param_value_types[current_meta_node_index]"
            :default_param_values="param_value_default_values[current_meta_node_index]"
            :values_for_params_for_configs="values_for_params_for_configs_for_meta_nodes[current_meta_node_index]"
            @goBack="goBack"
            @addValue="addValue"
            @changedValue="changedValue"
            @removeLastValue="removeLastValue"
            @insertConfig="insertConfig"
            @copyConfig="copyConfig"
            @removeConfig="removeConfig"
            @appendConfig="addNewDefaultConfig"/>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Watch } from "vue-property-decorator";
import PipelineConfigOverview from "../components/pipeline-configuration/PipelineConfigOverview.vue";
import DetailedConfigView from "../components/pipeline-configuration/DetailedConfigView.vue";
import {ConfigType } from '@/data/AdapterData';
import {ParamValue} from '@/data/ConfigData';
@Component({
    name: "Configure",
    components:  {
        PipelineConfigOverview,
        DetailedConfigView
    },
})


export default class Configure extends Vue {
    private no_meta_nodes = 4;
    private meta_node_ids = [
        "Hello1",
        "world2",
        "Hello",
        "Yo"
    ]
    private param_value_ids = [
        ["x", "y", "z", "z list"],
        ["gamma", "beta", "theta", "epsilon"],
        ["1", "2", "3", "4", "5", "6", "7"],
        ["VSA", "n-gram"]
    ]

    private param_value_types = [
        [ConfigType.INT, ConfigType.FLOAT, ConfigType.BOOL, ConfigType.BOOL_LIST],
        [ConfigType.STRING, ConfigType.INT_LIST, ConfigType.FLOAT_LIST, ConfigType.STRING_LIST],
        [ConfigType.INT, ConfigType.INT, ConfigType.INT, ConfigType.INT, ConfigType.INT, ConfigType.INT, ConfigType.INT],
        [ConfigType.STRING, ConfigType.INT]
    ]

    private param_value_default_values = [
        ["3", "0.1", "T", "[T, F]"],
        ["gamma", "[6,6,8]", "[0.6, 0.6, 0.8]", "['epsilon1', 'epsilon2']"],
        ["1", "2", "3", "4", "5", "6", "7"],
        ["bsc", "5"]
    ]
    private detailled_view = false; 
    private no_configs = 1;
    private configurations_per_config: number[] = [0];
    private current_meta_node_index = 0
    private current_meta_node_id = this.meta_node_ids[this.current_meta_node_index];
    private param_values_info: any = [];
    private previously_instantiated = false;
    private values_for_params_for_configs_for_meta_nodes!: any[]
    private view_width = Math.max(100, 25 * this.no_meta_nodes);

    mounted(): void {
        if (!this.previously_instantiated && this.checkSchemaFields()){
            this.addNewDefaultConfig();
            this.updateConfiguratiosPerConfig();
        }else{
            console.log("debug")
        }
    }

    checkSchemaFields(): boolean {
        return true;
    }

    @Watch("param_values_info")
    convert(): void {
        this.no_configs = this.param_values_info.length;
        this.updateConfiguratiosPerConfig();
        let top_level_list = []
        for (var meta_node = 0; meta_node < this.meta_node_ids.length; meta_node++){
            let meta_node_list: any[] = []
            top_level_list.push(meta_node_list)
            for (var config = 0; config < this.param_values_info.length; config++) {
                let meta_node_config_list: any[] = this.param_values_info[config][meta_node]
                top_level_list[meta_node].push(meta_node_config_list)
            }
        }
        this.values_for_params_for_configs_for_meta_nodes = top_level_list;
    }

    addValue(param_index: number, config_index: number, meta_node_index: number, new_value: string): void {
        this.param_values_info[config_index][meta_node_index][param_index].push(new_value);
        this.updateConfiguratiosPerConfig();
        console.log("we got " + this.configurations_per_config[config_index] + "configuration instances for config" + config_index)
    }

    changedValue(param_index: number, config_index: number, meta_node_index: number, new_value: ParamValue): void {
        console.log("old_value: " + this.param_values_info[config_index][meta_node_index][param_index][new_value.index])
        console.log("changed value: " + new_value.value);
        this.param_values_info[config_index][meta_node_index][param_index][new_value.index] = new_value.value
    }
    removeLastValue(param_index: number, config_index: number, meta_node_index: number): void {
        this.param_values_info[config_index][meta_node_index][param_index].pop();
        this.updateConfiguratiosPerConfig();
        console.log("we got " + this.configurations_per_config[config_index] + "configuration instances for config" + config_index)
    }

    private genDefaultConfig(): any[] {
        let default_pipeline_config = []
        for (var meta_node = 0; meta_node < this.meta_node_ids.length; meta_node++){
            let default_meta_node_config = []
            var no_params = this.param_value_ids[meta_node].length;
            for (var param_value = 0; param_value < no_params; param_value++){
                let param_config = [];
                param_config.push(this.param_value_default_values[meta_node][param_value])
                default_meta_node_config.push(param_config);
            }
            default_pipeline_config.push(default_meta_node_config);
        }
        return default_pipeline_config
    }
    addNewDefaultConfig(): void {
        this.param_values_info.push(this.genDefaultConfig());    
    }

    insertConfig(index: number): void {
        let arr1 = this.param_values_info.slice(0, index + 1);
        let arr2 = this.param_values_info.slice(index + 1, this.param_values_info.length);
        arr1.push(this.genDefaultConfig());
        this.param_values_info = arr1.concat(arr2);
        this.convert();
    }

    copyConfig(index: number): void {
        let arr1 = this.param_values_info.slice(0, index + 1);
        let arr2 = this.param_values_info.slice(index + 1, this.param_values_info.length);
        arr1.push(arr1[index]);
        this.param_values_info = arr1.concat(arr2);
        this.convert();
    }

    removeConfig(index: number): void {
        let arr1 = this.param_values_info.slice(0, index + 1);
        let arr2 = this.param_values_info.slice(index + 1, this.param_values_info.length);
        arr1.pop();
        this.param_values_info = arr1.concat(arr2);
        this.convert();
    }
    removeLastConfig(): void {
        this.param_values_info.pop();
    }

    updateConfiguratiosPerConfig(): void {
        for (var config = 0; config < this.no_configs; config++){
            var num = 1;
            for (var meta_node = 0; meta_node < this.meta_node_ids.length; meta_node++){
                var no_params = this.param_value_ids[meta_node].length;
                for (var param_value = 0; param_value < no_params; param_value++){
                    let no_params = this.param_values_info[config][meta_node][param_value].length;
                    if (no_params > 1){
                        num = num * no_params;
                    }
                }
            }
            this.configurations_per_config[config] = num;
        }
    }


    onMetaNodeCardClicked(meta_node_id: string, no_configs: number): void {
        this.current_meta_node_id = meta_node_id;
        let debug = true;
        for (var i = 0; i < this.meta_node_ids.length; i++){
            if (meta_node_id == this.meta_node_ids[i]) {
                debug = false;
                this.current_meta_node_index = i;
            }
        }
        if (debug) {
            console.log("WARNING: META NODE ID NOT FOUND");
        }
        this.no_configs = no_configs;
        this.detailled_view = true;
    }

    goBack(): void {
        this.detailled_view = false;
    }
}
</script>

<style>
.main-container {
    margin-left: 0%;
    margin-right: 0%;
    max-width: none;
}
</style>