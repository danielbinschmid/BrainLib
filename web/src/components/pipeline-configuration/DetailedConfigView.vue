<template>
    <div>
        <v-row class="mt-5">
            <v-col class="indent-col">
            </v-col>
            <v-col class="inline-col2">
                <div :style="{ width: configParamWidth + 'px' }">
                    <meta-node-config
                            :paramIds="paramIds"
                            :paramTypes="paramTypes"
                            :paramDefaultValues="defaultParamValues"
                            :valuesForParams="
                                valuesForParamsForConfigs[index]
                            "
                            :isHeader="true"
                            :freeze="freeze"
                            @addValue="addValue(...$event, index)"
                            @changedValue="changedValue(...$event, index)"
                            @removeValue="removeValue(...$event, index)"
                        />
                    <!--
                    <meta-pipeline-visualizer
                                id="configParams"
                                :metaNodeNames="paramIds"
                            />
                    -->
                </div>
            </v-col>    
        </v-row>
        
        <div class="horizontal" id="container-width">
            <v-row no-gutters>
                <v-col> </v-col>
            </v-row>
            <v-row v-for="(no, index) in noConfigs" :key="index + 'id'">
                <v-col class="indent-col">
                    <v-divider> </v-divider>
                    <div class="indent">
                        {{
                            configurationsPerConfig[index] +
                            instancesText(configurationsPerConfig[index])
                        }}
                    </div>
                    <div class="indent">
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="freeze"
                                    icon
                                    @click="insertConfig(index)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon> mdi-table-row-plus-after </v-icon>
                                </v-btn>
                            </template>
                            <span>insert new</span>
                        </v-tooltip>
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="freeze"
                                    icon
                                    @click="copyConfig(index)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon> mdi-content-copy </v-icon>
                                </v-btn>
                            </template>
                            <span>copy</span>
                        </v-tooltip>
                        <v-tooltip bottom>
                            <template v-slot:activator="{ on, attrs }">
                                <v-btn
                                    :disabled="freeze"
                                    icon
                                    @click="removeConfig(index)"
                                    v-bind="attrs"
                                    v-on="on"
                                >
                                    <v-icon> mdi-close-thick </v-icon>
                                </v-btn>
                            </template>
                            <span>delete</span>
                        </v-tooltip>
                    </div>
                </v-col>
                <v-col class="inline-col">
                    <div :style="{ width: configParamWidth + 'px' }">
                        <meta-node-config
                            :paramIds="paramIds"
                            :paramTypes="paramTypes"
                            :paramDefaultValues="defaultParamValues"
                            :valuesForParams="
                                valuesForParamsForConfigs[index]
                            "
                            :isHeader="false"
                            :freeze="freeze"
                            @addValue="addValue(...$event, index)"
                            @changedValue="changedValue(...$event, index)"
                            @removeValue="removeValue(...$event, index)"
                        />
                    </div>
                </v-col>
            </v-row>
            <v-row>
                <v-col class="indent-col">
                    <v-divider> </v-divider>
                    <div class="indent">
                            {{
                                totalConfigurations +
                                instancesText(totalConfigurations)
                            }}
                        </div>
                </v-col>
                <v-col class="inline-col">
                    <add-new-config
                        :canvasWidth="getWidth()"
                        @add="appendConfig()"
                    />
                </v-col>
            </v-row>
        </div>
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import MetaNodeConfig from "./detailedMetaNodeView/MetaNodeConfig.vue";
import { ConfigType, ParamValue } from "@/data/ConfigData";
import AddNewConfig from "./overviewView/AddNewConfig.vue";
import MetaPipelineVisualizer from "./overviewView/MetaPipelineVisualizer.vue";
@Component({
    name: "detailed-config-view",
    components: {
        MetaNodeConfig,
        AddNewConfig,
        MetaPipelineVisualizer,
    },
})
export default class DetailedConfigView extends Vue {
    private configParamWidth = 0;
    private paramProportion = 0.25;

    @Prop()
    private paramIds!: string[];

    @Prop()
    private paramTypes!: ConfigType[];

    @Prop()
    private defaultParamValues!: string[];

    @Prop()
    private noConfigs!: number;

    @Prop()
    private metaNodeId!: string;

    @Prop()
    private metaNodeIndex!: number;

    @Prop()
    private valuesForParamsForConfigs!: any[];

    @Prop()
    private configurationsPerConfig!: number[];

    @Prop()
    private totalConfigurations!: number;

    @Prop()
    private freeze!: boolean;


    getWidth(): number {
        var summedWidth = Math.ceil(
            this.paramIds.length * this.paramProportion * window.innerWidth
        );
        if (summedWidth > window.innerWidth) {
            return summedWidth;
        } else {
            return window.innerWidth * 0.8;
        }
    }

    mounted(): void {
        this.$nextTick(() => {
            this.configParamWidth = this.getWidth();
        });
    }

    created(): void {
        window.addEventListener("resize", this.onResize);
    }
    destroyed(): void {
        window.removeEventListener("resize", this.onResize);
    }

    onResize(): void {
        this.configParamWidth = this.getWidth();
    }
    goBack(): void {
        this.$emit("goBack", true);
    }

    addValue(
        paramIndex: number,
        newValue: any,
        insertIndex: number,
        configIndex: number
    ): void {
        this.$emit(
            "addValue",
            paramIndex,
            configIndex,
            this.metaNodeIndex,
            newValue,
            insertIndex
        );
    }

    changedValue(
        paramIndex: number,
        newValue: ParamValue,
        configIndex: number
    ) {
        this.$emit(
            "changedValue",
            paramIndex,
            configIndex,
            this.metaNodeIndex,
            newValue
        );
    }

    removeValue(paramIndex: number, paramValueIndex: number,configIndex: number): void {
        this.$emit(
            "removeValue",
            paramIndex,
            configIndex,
            this.metaNodeIndex,
            paramValueIndex
        );
    }

    instancesText(num: number): string {
        if (num != 1) {
            return " instances";
        } else {
            return " instance";
        }
    }

    appendConfig(): void {
        if (!this.freeze) {
            this.$emit("appendConfig");
        }
    }

    insertConfig(index: number) {
        this.$emit("insertConfig", index);
    }

    copyConfig(index: number) {
        this.$emit("copyConfig", index);
    }

    removeConfig(index: number) {
        this.$emit("removeConfig", index);
    }
}
</script>

<style scoped>
.indent-col {
    display: inline-block;
    width: 5%;
    max-width: 10%;
}

.inline-col {
    display: inline-block;
    width: 5%;
}

.inline-col2 {
    display: inline-block;
    width: 5%;
    padding-top: 0px;
}

.title-card {
    margin-left: auto;
    margin-right: auto;
    max-width: 20%;
}

.config-param {
    display: inline-block;
    position: relative;
}

.horizontal {
    width: 100%;
    white-space: nowrap;
}

.col {
    display: inline-block;
    width: 5%;
}

.divider {
    color: blue;
}

.indent-col .indent {
    width: fit-content;
    display: block;
    color: rgb(54, 133, 252);
    margin-left: auto;
    margin-right: auto;
}
</style>