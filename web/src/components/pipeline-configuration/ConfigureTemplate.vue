<template>
    <div class="main-wrapper" v-if="metaNodesRendered">
        <page-title backButton :title="pageTitle" @back="goBack" class="mx-5 mt-3">
            <v-form v-model="inputValid">
                <v-text-field
                    v-if="!freeze"
                    class="ml-5 execute-text-field"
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
        <div class="content-wrapper px-5">
            <div v-if="!detailedView">
                <pipeline-config-overview
                    :noConfigs="noConfigs"
                    :metaNodeIds="metaNodeIds"
                    :configurationsPerConfig="configurationsPerConfig"
                    :paramValueInfo="paramValuesInfo"
                    :viewWidth="viewWidth"
                    :freeze="freeze"
                    :totalConfigurations="totalConfigurations"
                    @metaNodeCardClicked="onMetaNodeCardClicked"
                    @metaNodeClicked="metaNodeClicked"
                    @addConfig="addNewDefaultConfig"
                    @insert="insertConfig"
                    @copy="copyConfig"
                    @remove="removeConfig"
                    @execute="executeMetaPipelineConfigSet"
                />
            </div>
            <div v-if="detailedView">
                <detailed-config-view
                    :totalConfigurations="totalConfigurations"
                    :configurationsPerConfig="configurationsPerConfig"
                    :noConfigs="noConfigs"
                    :metaNodeId="currentMetaNodeId"
                    :metaNodeIndex="currentMetaNodeIndex"
                    :paramIds="paramValueIds[currentMetaNodeIndex]"
                    :paramTypes="paramValueTypes[currentMetaNodeIndex]"
                    :defaultParamValues="
                        paramValueDefaultValues[currentMetaNodeIndex]
                    "
                    :valuesForParamsForConfigs="
                        valuesForParamsForConfigsForMetaNodes[
                            currentMetaNodeIndex
                        ]
                    "
                    :freeze="freeze"
                    @addValue="addValue"
                    @changedValue="changedValue"
                    @removeValue="removeValue"
                    @insertConfig="insertConfig"
                    @copyConfig="copyConfig"
                    @removeConfig="removeConfig"
                    @appendConfig="addNewDefaultConfig"
                />
            </div>
        </div>
    </div>
</template>



<script lang="ts">
import Vue from "vue";
import { Component, Watch, Prop } from "vue-property-decorator";
import PipelineConfigOverview from "./PipelineConfigOverview.vue";
import DetailedConfigView from "./DetailedConfigView.vue";
import { ParamValue, MetaNode } from "@/data/ConfigData";
import { cloneDeep } from "lodash";
import * as api from "@/data/api";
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

    @Prop({default: null})
    private pipelineConfigSet!: api.MetaPipelineConfigSet | null;

    @Prop()
    metaNodes!: MetaNode[];

    @Prop()
    private freeze!: boolean;

    @Prop()
    private pipelineId!: string;

    private metaNodesRendered = false;
    private noMetaNodes = 0;
    private metaNodeIds: string[] = [];
    private paramValueIds: any[] = [];
    private paramValueTypes: any[] = [];
    private paramValueDefaultValues: any[] = [];

    private detailedView = false;
    private noConfigs = 1;
    private configurationsPerConfig: number[] = [0];
    private totalConfigurations = 0;
    private currentMetaNodeIndex = 0;
    private currentMetaNodeId =
        this.metaNodeIds[this.currentMetaNodeIndex];
    private paramValuesInfo: any[] = [];
    private previouslyInstantiated = false;
    private valuesForParamsForConfigsForMetaNodes!: any[];
    private viewWidth = Math.max(100, 25 * this.noMetaNodes);

    @Watch("pipelineConfigSet")
    private initializeView(): void {
        if (this.pipelineConfigSet != undefined && this.freeze) {
                this.initializeParamValuesInfoViaConfigSet(
                    this.pipelineConfigSet
                );
        }
    }

    mounted(): void {
        this.renderMetaNodeInfo();
        if (!this.previouslyInstantiated && this.checkSchemaFields()) {
            this.addNewDefaultConfig();
            this.initializeView();
            this.updateConfiguratiosPerConfig();
        }
    }
    private get pageTitle(): string {
        if (this.detailedView) {
            return "Meta Node: " + this.currentMetaNodeId;
        } else {
            if (this.freeze) {
                return "Execution config: " + this.$route.params.id;
            } else {
                return "Execute pipeline: " + this.pipelineId;
            }
        }
    }
    initializeParamValuesInfoViaConfigSet(
        pipelineConfigSet: api.MetaPipelineConfigSet
    ): void {
        this.paramValuesInfo = [];
        // iterate through configs of pipelineConfigSet
        for (let config of pipelineConfigSet.metaPipelineConfigs) {
            // iterate through meta nodes of this.metaNodes
            var metaNodeIndex = 0;
            let configArray: any[] = [];
            for (let metaNode of this.metaNodes) {
                let metaNodeConfigArray: any[] = [];
                if (
                    metaNode.id != config.extendedConfigs[metaNodeIndex].id
                ) {
                    this.$notifications.showError("meta node not found");
                }
                // iterate though config params of meta node
                for (let configParam of metaNode.params) {
                    let configParamArray: any[] = [];
                    // append according configParamValue of pipelineConfigSet to paramValuesInfo
                    let extendedParamIds: string[] = [];
                    for (let extendedParam of config.extendedConfigs[
                        metaNodeIndex
                    ].extendedParams) {
                        extendedParamIds.push(extendedParam.identifier);
                    }
                    if (extendedParamIds.indexOf(configParam.paramId) > -1) {
                        // either default value if no corresponding extended config exists
                        configParamArray.push(configParam.defaultValue);
                    } else {
                        for (let configValue of config.extendedConfigs[
                            metaNodeIndex
                        ].extendedParams[
                            extendedParamIds.indexOf(configParam.paramId)
                        ].values) {
                            configParamArray.push(configValue);
                        }
                    }
                    metaNodeConfigArray.push(configParamArray);
                }
                metaNodeIndex++;
                configArray.push(metaNodeConfigArray);
            }
            this.paramValuesInfo.push(configArray);
        }
    }

    renderMetaNodeInfo(): void {
        this.noMetaNodes = this.metaNodes.length;
        for (
            var metaIndex = 0;
            metaIndex < this.metaNodes.length;
            metaIndex++
        ) {
            this.metaNodeIds.push(this.metaNodes[metaIndex].id);
            let paramIds = [];
            let paramDefaults = [];
            let types = [];
            for (
                var paramIndex = 0;
                paramIndex < this.metaNodes[metaIndex].params.length;
                paramIndex++
            ) {
                paramIds.push(
                    this.metaNodes[metaIndex].params[paramIndex].paramId
                );
                paramDefaults.push(
                    this.metaNodes[metaIndex].params[paramIndex]
                        .defaultValue
                );
                types.push(
                    this.metaNodes[metaIndex].params[paramIndex].type
                );
            }
            this.paramValueIds.push(paramIds);
            this.paramValueDefaultValues.push(paramDefaults);
            this.paramValueTypes.push(types);
            this.viewWidth = Math.max(95, 25 * this.noMetaNodes);
        }
        this.metaNodesRendered = true;
    }

    checkSchemaFields(): boolean {
        return true;
    }

    @Watch("paramValuesInfo")
    convert(): void {
        this.noConfigs = this.paramValuesInfo.length;
        this.updateConfiguratiosPerConfig();
        let topLevelList = [];
        for (
            var metaNode = 0;
            metaNode < this.metaNodeIds.length;
            metaNode++
        ) {
            let metaNodeList: any[] = [];
            topLevelList.push(metaNodeList);
            for (
                var config = 0;
                config < this.paramValuesInfo.length;
                config++
            ) {
                let metaNodeConfigList: any[] =
                    this.paramValuesInfo[config][metaNode];
                topLevelList[metaNode].push(metaNodeConfigList);
            }
        }
        this.valuesForParamsForConfigsForMetaNodes = topLevelList;
    }

    addValue(
        paramIndex: number,
        configIndex: number,
        metaNodeIndex: number,
        newValue: any,
        insertIndex: number,
    ): void {
        this.paramValuesInfo[configIndex][metaNodeIndex][paramIndex].splice(
            insertIndex, 0, newValue
        );
        this.updateConfiguratiosPerConfig();
    }

    changedValue(
        paramIndex: number,
        configIndex: number,
        metaNodeIndex: number,
        newValue: ParamValue
    ): void {
        this.paramValuesInfo[configIndex][metaNodeIndex][paramIndex][
            newValue.index
        ] = newValue.value;
        this.updateConfiguratiosPerConfig();
    }
    removeValue(
        paramIndex: number,
        configIndex: number,
        metaNodeIndex: number,
        paramValueIndex: number
    ): void {
        this.paramValuesInfo[configIndex][metaNodeIndex][
            paramIndex
        ].splice(paramValueIndex, 1);
        this.updateConfiguratiosPerConfig();
    }

    private genDefaultConfig(): any[] {
        let defaultPipelineConfig = [];
        for (
            var metaNode = 0;
            metaNode < this.metaNodeIds.length;
            metaNode++
        ) {
            let defaultMetaNodeConfig = [];
            var noParams = this.paramValueIds[metaNode].length;
            for (var paramValue = 0; paramValue < noParams; paramValue++) {
                let paramConfig = [];
                paramConfig.push(
                    this.paramValueDefaultValues[metaNode][paramValue]
                );
                defaultMetaNodeConfig.push(paramConfig);
            }
            defaultPipelineConfig.push(defaultMetaNodeConfig);
        }
        return defaultPipelineConfig;
    }
    addNewDefaultConfig(): void {
        this.paramValuesInfo.push(this.genDefaultConfig());
    }

    insertConfig(index: number): void {
        if (!this.freeze) {
            let arr1 = this.paramValuesInfo.slice(0, index + 1);
            let arr2 = this.paramValuesInfo.slice(
                index + 1,
                this.paramValuesInfo.length
            );
            arr1.push(this.genDefaultConfig());
            this.paramValuesInfo = arr1.concat(arr2);
            this.convert();
        }
    }

    copyConfig(index: number): void {
        if (!this.freeze) {
            let arr1 = this.paramValuesInfo.slice(0, index + 1);
            let arr2 = this.paramValuesInfo.slice(
                index + 1,
                this.paramValuesInfo.length
            );
            let ob = cloneDeep(arr1[index]);
            arr1.push(ob);
            this.paramValuesInfo = arr1.concat(arr2);
            this.convert();
        }
    }

    removeConfig(index: number): void {
        if (!this.freeze) {
            let arr1 = this.paramValuesInfo.slice(0, index + 1);
            let arr2 = this.paramValuesInfo.slice(
                index + 1,
                this.paramValuesInfo.length
            );
            arr1.pop();
            this.paramValuesInfo = arr1.concat(arr2);
            this.noConfigs -= 1;
            this.convert();
        }
    }
    removeLastConfig(): void {
        if (!this.freeze) {
            this.paramValuesInfo.pop();
        }
    }

    updateConfiguratiosPerConfig(): void {
        this.configurationsPerConfig = [];
        for (var config = 0; config < this.noConfigs; config++) {
            var num = 1;
            for (
                var metaNode = 0;
                metaNode < this.metaNodeIds.length;
                metaNode++
            ) {
                var noParams = this.paramValueIds[metaNode].length;
                for (
                    var paramValue = 0;
                    paramValue < noParams;
                    paramValue++
                ) {
                    var counter = 0;
                    for (let value of this.paramValuesInfo[config][metaNode][
                        paramValue
                    ]) {
                        if (value != undefined) {
                            counter++;
                        }
                    }
                    num = num * counter;
                }
            }
            this.configurationsPerConfig[config] = num;
        }
        let total = 0;
        for (const configs of this.configurationsPerConfig) {
            total += configs;
        }
        this.totalConfigurations = total;
    }

    onMetaNodeCardClicked(metaNodeId: string, noConfigs: number): void {
        this.currentMetaNodeId = metaNodeId;
        let debug = true;
        for (var i = 0; i < this.metaNodeIds.length; i++) {
            if (metaNodeId == this.metaNodeIds[i]) {
                debug = false;
                this.currentMetaNodeIndex = i;
            }
        }
        if (debug) {
            this.$notifications.showError("meta node not found");
        }
        this.noConfigs = noConfigs;
        this.detailedView = true;
    }

    metaNodeClicked(metaNodeIndex: number): void {
        this.currentMetaNodeIndex = metaNodeIndex;
        this.detailedView = true;
    }

    goBack(): void {
        if (this.detailedView) {
            this.detailedView = false;
        } else {
            if (this.freeze) {
                this.$router.push(`/executions`);
            }else{
                this.$router.push(`/pipelines`);
            }
            
        }
    }

    async executeMetaPipelineConfigSet(): Promise<void> {
        let metaPipelineConfigSet: api.MetaPipelineConfigSet = {
            metaPipelineConfigs: [],
        };
        for (
            var configIndex = 0;
            configIndex < this.paramValuesInfo.length;
            configIndex++
        ) {
            let empty = false;
            let metaPipelineConfig: api.MetaPipelineConfig = {
                extendedConfigs: [],
            };
            for (
                var metaNodeIndex = 0;
                metaNodeIndex < this.paramValuesInfo[configIndex].length;
                metaNodeIndex++
            ) {
                let metaNodeConfig: api.MetaNodeConfig = {
                    id: this.metaNodeIds[metaNodeIndex],
                    extendedParams: [],
                };
                for (
                    var configParamIndex = 0;
                    configParamIndex <
                    this.paramValuesInfo[configIndex][metaNodeIndex].length;
                    configParamIndex++
                ) {
                    // check if length is bigger than 1
                    // if length == 1, check if value equals default value
                    let extendedParam: api.ConfigParamValues = {
                        identifier:
                            this.paramValueIds[metaNodeIndex][
                                configParamIndex
                            ],
                        values: [],
                    };
                    for (let paramValue of this.paramValuesInfo[configIndex][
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
.main-wrapper {
    height: calc(100vh - 64px);
    display: flex;
    flex-direction: column;
    overflow: hidden;
}

.content-wrapper {
    width: 100%;
    flex-grow: 1;
    overflow: auto;
}

.execute-text-field {
    min-width: 300px;
}
</style>