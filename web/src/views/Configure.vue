<template>
    <v-container>
        <div v-if="!detailled_view">
            <pipeline-config-overview 
            :no_configs="no_configs"
            :meta_node_ids="meta_node_ids"
            :configurations_per_config="configurations_per_config"
            :param_value_info="param_values_info"
            @meta_node_card_clicked="onMetaNodeCardClicked"
            @add_config="addNewDefaultConfig"
            @removeLastConfig="removeLastConfig"/>
        </div>
        <div v-if="detailled_view">
            <detailed-config-view 
            :no_configs="no_configs"
            :meta_node_id="current_meta_node_id"
            :meta_node_index="current_meta_node_index"
            :param_ids="param_value_ids[current_meta_node_index]"
            :param_types="param_value_types[current_meta_node_index]"
            :default_param_values="param_value_default_values[current_meta_node_index]"
            :values_for_params_for_configs="values_for_params_for_configs_for_meta_nodes[current_meta_node_index]"
            @goBack="goBack"
            @addValue="addValue"
            @removeLastValue="removeLastValue"/>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Watch } from "vue-property-decorator";
import PipelineConfigOverview from "../components/pipeline-configuration/PipelineConfigOverview.vue";
import DetailedConfigView from "../components/pipeline-configuration/DetailedConfigView.vue";
@Component({
    name: "Configure",
    components:  {
        PipelineConfigOverview,
        DetailedConfigView
    },
})


export default class Configure extends Vue {
    private meta_node_ids = [
        "Hello1",
        "world2",
        "Hello",
        "Yo"
    ]
    private param_value_ids = [
        ["x", "y"],
        ["gamma", "beta", "theta", "epsilon"],
        ["1", "2", "3", "4", "5", "6", "7"],
        ["VSA", "n-gram"]
    ]

    private param_value_types = [
        ["int", "float"],
        ["string", "List[int]", "List[float]", "List[string]"],
        ["int", "int", "int", "int", "int", "int", "int"],
        ["string", "int"]
    ]

    private param_value_default_values = [
        ["3", "0.1"],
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

    mounted(): void {
        if (!this.previously_instantiated && this.checkSchemaFields()){
            this.addNewDefaultConfig();
            console.log(this.param_values_info);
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
        console.log("Watched!")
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
        console.log("new value: " + new_value);
        console.log("param index: " + param_index);
        console.log("config index:" + config_index);
        console.log("meta node index: " + meta_node_index);
        this.param_values_info[config_index][meta_node_index][param_index].push(new_value);
        this.updateConfiguratiosPerConfig();
        console.log("we got " + this.configurations_per_config[config_index] + "configuration instances for config" + config_index)
    }
    removeLastValue(param_index: number, config_index: number, meta_node_index: number): void {
        this.param_values_info[config_index][meta_node_index][param_index].pop();
        this.updateConfiguratiosPerConfig();
        console.log("we got " + this.configurations_per_config[config_index] + "configuration instances for config" + config_index)
    }

    addNewDefaultConfig(): void {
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
        this.param_values_info.push(default_pipeline_config);    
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
                console.log(this.current_meta_node_index);
            }
        }
        if (debug) {
            console.log("WARNING: META NODE ID NOT FOUND");
        }
        this.no_configs = no_configs;
        this.detailled_view = true;
        console.log(this.detailled_view);
    }

    goBack(): void {
        this.detailled_view = false;
    }
}
</script>

<style>
</style>