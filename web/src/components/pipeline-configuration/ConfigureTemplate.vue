<template>
    <div>
        <page-title backButton :title="pageTitle" @back="goBack">
            <v-form v-model="inputValid">
                <v-text-field
                    v-if="!freeze"
                    class="ml-5"
                    v-model="id"
                    label="execution id"
                    hint="WARNING: Leading and trailing spaces will be deleted from the input."
                    persistent-hint
                    :rules="[
                        () => !!id || 'This field is required',
                        emptyIDCheck,
                        noWhitespaceIDCheck,
                    ]"
                    :error-messages="errorMessages"
                    @input="uniqueIDCheck()"
                    required
                >
                    <template v-slot:prepend>
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="!inputValid"
                                    color="primary"
                                    icon
                                    @click="executeMetaPipelineConfigSet()"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon large> mdi-play </v-icon>
                                </v-btn>
                            </template>
                            <span>{{ "execute configuration" }}</span>
                        </v-tooltip>
                    </template>
                </v-text-field>
            </v-form>
        </page-title>

        <div v-if="!detailled_view">
            <pipeline-config-overview
                :no_configs="no_configs"
                :meta_node_ids="meta_node_ids"
                :configurations_per_config="configurations_per_config"
                :param_value_info="param_values_info"
                :view_width="view_width"
                :freeze="freeze"
                @meta_node_card_clicked="onMetaNodeCardClicked"
                @add_config="addNewDefaultConfig"
                @insert="insertConfig"
                @copy="copyConfig"
                @remove="removeConfig"
                @execute="executeMetaPipelineConfigSet"
            />
        </div>
        <div v-if="detailled_view">
            <detailed-config-view
                :configurations_per_config="configurations_per_config"
                :no_configs="no_configs"
                :meta_node_id="current_meta_node_id"
                :meta_node_index="current_meta_node_index"
                :param_ids="param_value_ids[current_meta_node_index]"
                :param_types="param_value_types[current_meta_node_index]"
                :default_param_values="
                    param_value_default_values[current_meta_node_index]
                "
                :values_for_params_for_configs="
                    values_for_params_for_configs_for_meta_nodes[
                        current_meta_node_index
                    ]
                "
                :freeze="freeze"
                @addValue="addValue"
                @changedValue="changedValue"
                @removeLastValue="removeLastValue"
                @insertConfig="insertConfig"
                @copyConfig="copyConfig"
                @removeConfig="removeConfig"
                @appendConfig="addNewDefaultConfig"
            />
        </div>
    </div>
</template>



<script lang="ts">
import Vue from "vue";
import { Component, Watch, Prop } from "vue-property-decorator";
import PipelineConfigOverview from "./PipelineConfigOverview.vue";
import DetailedConfigView from "./DetailedConfigView.vue";
import { ConfigType } from "@/data/ConfigData";
import { ParamValue, MetaNode } from "@/data/ConfigData";
import { cloneDeep } from "lodash";
import * as api from "@/data/api";
import MetaPipelineConfig from "./overview_view/MetaPipelineConfig.vue";
import MetaNodeConfig from "./detailed_meta_node_view/MetaNodeConfig.vue";
import PageTitle from "@/components/PageTitle.vue";
import { fixedEncodeURIComponent, isPipelineExecutionIdAvailable, addExecution } from "@/api";

@Component({
    name: "configure-template",
    components: {
        PipelineConfigOverview,
        DetailedConfigView,
        PageTitle,
    },
})
export default class ConfigureTemplate extends Vue {
    /**
     * Id of the Execution
     */
    private id = "";
    /**
     * Error messages for id input
     */
    private errorMessages: string[] = [];
    /**
     * Is the id valid
     */
    private inputValid = false;

    /**
     * Trimmed id
     */
    private get trimmedId(): string {
        return this.id.trim();
    }

    /**
     * Checks whether the specified execution id is already taken.
     */
    private async uniqueIDCheck(): Promise<void> {
        if (!(await isPipelineExecutionIdAvailable(this.trimmedId))) {
            this.errorMessages = ["This id is not available"];
        } else {
            this.errorMessages = [];
        }
    }

    /**
     * Checks whether the id input field is empty.
     */
    private emptyIDCheck(): boolean | string {
        return this.trimmedId != "" || "The id must not be blank or empty";
    }

    /**
     * Checks that the id does not contain whitespace
     */
    private noWhitespaceIDCheck(): boolean | string {
        return (
            !/\s/.test(this.trimmedId) ||
            "The id must not contain whitespace characters"
        );
    }

    @Prop()
    private pipeline_config_set: api.MetaPipelineConfigSet | undefined =
        undefined;

    @Prop()
    meta_nodes!: MetaNode[];

    @Prop()
    private freeze!: boolean;

    @Prop()
    private pipelineId!: string;

    private no_meta_nodes = 0;
    private meta_node_ids: string[] = [];
    private param_value_ids: any[] = [];
    private param_value_types: any[] = [];
    private param_value_default_values: any[] = [];

    private detailled_view = false;
    private no_configs = 1;
    private configurations_per_config: number[] = [0];
    private current_meta_node_index = 0;
    private current_meta_node_id =
        this.meta_node_ids[this.current_meta_node_index];
    private param_values_info: any[] = [];
    private previously_instantiated = false;
    private values_for_params_for_configs_for_meta_nodes!: any[];
    private view_width = Math.max(100, 25 * this.no_meta_nodes);

    mounted(): void {
        this.renderMetaNodeInfo();
        if (!this.previously_instantiated && this.checkSchemaFields()) {
            this.addNewDefaultConfig();
            if (this.pipeline_config_set != undefined && this.freeze) {
                this.initializeParamValuesInfoViaConfigSet(
                    this.pipeline_config_set
                );
            }
            this.updateConfiguratiosPerConfig();
        } else {
            console.log("debug");
        }
    }
    private get pageTitle(): string {
        if (this.freeze) {
            return "test freete";
        } else {
            return "Execute pipeline: " + this.pipelineId;
        }
    }
    initializeParamValuesInfoViaConfigSet(
        pipelineConfigSet: api.MetaPipelineConfigSet
    ): void {
        this.param_values_info = [];
        // iterate through configs of pipelineConfigSet
        for (let config of pipelineConfigSet.metaPipelineConfigs) {
            // iterate through meta nodes of this.meta_nodes
            var meta_node_index = 0;
            let configArray: any[] = [];
            for (let meta_node of this.meta_nodes) {
                let metaNodeConfigArray: any[] = [];
                if (
                    meta_node.id != config.extendedConfigs[meta_node_index].id
                ) {
                    console.log("MetaNodeIdIndexError");
                }
                // iterate though config params of meta node
                for (let config_param of meta_node.params) {
                    let configParamArray: any[] = [];
                    // append according config_param_value of pipelineConfigSet to paramValuesInfo
                    let extendedParamIds: string[] = [];
                    for (let extendedParam of config.extendedConfigs[
                        meta_node_index
                    ].extendedParams) {
                        extendedParamIds.push(extendedParam.identifier);
                    }
                    if (extendedParamIds.indexOf(config_param.param_id) > -1) {
                        // either default value if no corresponding extended config exists
                        configParamArray.push(config_param.default_value);
                    } else {
                        for (let configValue of config.extendedConfigs[
                            meta_node_index
                        ].extendedParams[
                            extendedParamIds.indexOf(config_param.param_id)
                        ].values) {
                            configParamArray.push(configValue);
                        }
                    }
                    metaNodeConfigArray.push(configParamArray);
                }
                meta_node_index++;
                configArray.push(metaNodeConfigArray);
            }
            this.param_values_info.push(configArray);
        }
    }

    renderMetaNodeInfo(): void {
        this.no_meta_nodes = this.meta_nodes.length;
        for (
            var meta_index = 0;
            meta_index < this.meta_nodes.length;
            meta_index++
        ) {
            this.meta_node_ids.push(this.meta_nodes[meta_index].id);
            let param_ids = [];
            let param_defaults = [];
            let types = [];
            for (
                var param_index = 0;
                param_index < this.meta_nodes[meta_index].params.length;
                param_index++
            ) {
                param_ids.push(
                    this.meta_nodes[meta_index].params[param_index].param_id
                );
                param_defaults.push(
                    this.meta_nodes[meta_index].params[param_index]
                        .default_value
                );
                types.push(
                    this.meta_nodes[meta_index].params[param_index].type
                );
            }
            this.param_value_ids.push(param_ids);
            this.param_value_default_values.push(param_defaults);
            this.param_value_types.push(types);
            this.view_width = Math.max(80, 25 * this.no_meta_nodes);
        }
    }

    checkSchemaFields(): boolean {
        return true;
    }

    @Watch("param_values_info")
    convert(): void {
        this.no_configs = this.param_values_info.length;
        this.updateConfiguratiosPerConfig();
        let top_level_list = [];
        for (
            var meta_node = 0;
            meta_node < this.meta_node_ids.length;
            meta_node++
        ) {
            let meta_node_list: any[] = [];
            top_level_list.push(meta_node_list);
            for (
                var config = 0;
                config < this.param_values_info.length;
                config++
            ) {
                let meta_node_config_list: any[] =
                    this.param_values_info[config][meta_node];
                top_level_list[meta_node].push(meta_node_config_list);
            }
        }
        this.values_for_params_for_configs_for_meta_nodes = top_level_list;
    }

    addValue(
        param_index: number,
        config_index: number,
        meta_node_index: number,
        new_value: string
    ): void {
        this.param_values_info[config_index][meta_node_index][param_index].push(
            new_value
        );
        this.updateConfiguratiosPerConfig();
        console.log(
            "we got " +
                this.configurations_per_config[config_index] +
                "configuration instances for config" +
                config_index
        );
    }

    changedValue(
        param_index: number,
        config_index: number,
        meta_node_index: number,
        new_value: ParamValue
    ): void {
        console.log(
            "old_value: " +
                this.param_values_info[config_index][meta_node_index][
                    param_index
                ][new_value.index]
        );
        console.log("changed value: " + new_value.value);
        this.param_values_info[config_index][meta_node_index][param_index][
            new_value.index
        ] = new_value.value;
        this.updateConfiguratiosPerConfig();
    }
    removeLastValue(
        param_index: number,
        config_index: number,
        meta_node_index: number
    ): void {
        this.param_values_info[config_index][meta_node_index][
            param_index
        ].pop();
        this.updateConfiguratiosPerConfig();
        console.log(
            "we got " +
                this.configurations_per_config[config_index] +
                "configuration instances for config" +
                config_index
        );
    }

    private genDefaultConfig(): any[] {
        let default_pipeline_config = [];
        for (
            var meta_node = 0;
            meta_node < this.meta_node_ids.length;
            meta_node++
        ) {
            let default_meta_node_config = [];
            var no_params = this.param_value_ids[meta_node].length;
            for (var param_value = 0; param_value < no_params; param_value++) {
                let param_config = [];
                param_config.push(
                    this.param_value_default_values[meta_node][param_value]
                );
                default_meta_node_config.push(param_config);
            }
            default_pipeline_config.push(default_meta_node_config);
        }
        return default_pipeline_config;
    }
    addNewDefaultConfig(): void {
        this.param_values_info.push(this.genDefaultConfig());
    }

    insertConfig(index: number): void {
        if (!this.freeze) {
            let arr1 = this.param_values_info.slice(0, index + 1);
            let arr2 = this.param_values_info.slice(
                index + 1,
                this.param_values_info.length
            );
            arr1.push(this.genDefaultConfig());
            this.param_values_info = arr1.concat(arr2);
            this.convert();
        }
    }

    copyConfig(index: number): void {
        if (!this.freeze) {
            let arr1 = this.param_values_info.slice(0, index + 1);
            let arr2 = this.param_values_info.slice(
                index + 1,
                this.param_values_info.length
            );
            let ob = cloneDeep(arr1[index]);
            arr1.push(ob);
            this.param_values_info = arr1.concat(arr2);
            this.convert();
        }
    }

    removeConfig(index: number): void {
        if (!this.freeze) {
            let arr1 = this.param_values_info.slice(0, index + 1);
            let arr2 = this.param_values_info.slice(
                index + 1,
                this.param_values_info.length
            );
            arr1.pop();
            this.param_values_info = arr1.concat(arr2);
            this.convert();
        }
    }
    removeLastConfig(): void {
        if (!this.freeze) {
            this.param_values_info.pop();
        }
    }

    updateConfiguratiosPerConfig(): void {
        for (var config = 0; config < this.no_configs; config++) {
            var num = 1;
            for (
                var meta_node = 0;
                meta_node < this.meta_node_ids.length;
                meta_node++
            ) {
                var no_params = this.param_value_ids[meta_node].length;
                for (
                    var param_value = 0;
                    param_value < no_params;
                    param_value++
                ) {
                    var counter = 0;
                    for (let value of this.param_values_info[config][meta_node][
                        param_value
                    ]) {
                        if (value != undefined) {
                            counter++;
                        } else {
                            console.log(
                                "undefined for config " +
                                    config +
                                    " meta node " +
                                    meta_node +
                                    " param_value " +
                                    param_value
                            );
                        }
                    }
                    num = num * counter;
                }
            }
            this.configurations_per_config[config] = num;
        }
    }

    onMetaNodeCardClicked(meta_node_id: string, no_configs: number): void {
        this.current_meta_node_id = meta_node_id;
        let debug = true;
        for (var i = 0; i < this.meta_node_ids.length; i++) {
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
        if (this.detailled_view) {
            this.detailled_view = false;
        } else {
            this.$router.push(`/pipelines`);
        }
    }

    async executeMetaPipelineConfigSet(): Promise<void> {
        console.log("runn");
        let metaPipelineConfigSet: api.MetaPipelineConfigSet = {
            metaPipelineConfigs: [],
        };
        for (
            var configIndex = 0;
            configIndex < this.param_values_info.length;
            configIndex++
        ) {
            let empty = false;
            let metaPipelineConfig: api.MetaPipelineConfig = {
                extendedConfigs: [],
            };
            for (
                var metaNodeIndex = 0;
                metaNodeIndex < this.param_values_info[configIndex].length;
                metaNodeIndex++
            ) {
                let metaNodeConfig: api.MetaNodeConfig = {
                    id: this.meta_node_ids[metaNodeIndex],
                    extendedParams: [],
                };
                for (
                    var configParamIndex = 0;
                    configParamIndex <
                    this.param_values_info[configIndex][metaNodeIndex].length;
                    configParamIndex++
                ) {
                    // check if length is bigger than 1
                    // if length == 1, check if value equals default value
                    let extendedParam: api.ConfigParamValues = {
                        identifier:
                            this.param_value_ids[metaNodeIndex][
                                configParamIndex
                            ],
                        values: [],
                    };
                    for (let paramValue of this.param_values_info[configIndex][
                        metaNodeIndex
                    ][configParamIndex]) {
                        if (paramValue != undefined) {
                            extendedParam.values.push(paramValue);
                        }
                    }
                    if (extendedParam.values.length == 0) {
                        empty = true;
                    } else {
                        metaNodeConfig.extendedParams.push(extendedParam);
                    }
                }
                // TODO: here there could unnecessary MetaNodeConfigs be discarded
                metaPipelineConfig.extendedConfigs.push(metaNodeConfig);
            }
            if (!empty) {
                metaPipelineConfigSet.metaPipelineConfigs.push(
                    metaPipelineConfig
                );
            }
        }
        await addExecution(this.trimmedId, this.pipelineId, metaPipelineConfigSet);
        this.$router.push("/executions")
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