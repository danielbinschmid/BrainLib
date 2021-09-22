<template>
    <v-container class="no-margin">
        <div class="outer-wrapper">
            <div class="wrapper" :style="{ width: viewWidth + 'vw' }">
                <v-row no-gutters>
                    <v-col class="indent-col"> </v-col>
                    <v-col class="inline-col">
                        <meta-pipeline-visualizer
                            id="pipeline"
                            :metaNodeNames="metaNodeIds"
                            @metaNodeCardPressed="onMetaNodeCard"
                        />
                    </v-col>
                </v-row>

                <!--
                        configuration columns
                    -->
                <v-row v-for="(x, index) in noConfigs" :key="index + 'id'">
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
                                        @click="insertConfiguration(index)"
                                        v-bind="attrs"
                                        v-on="on"
                                    >
                                        <v-icon>
                                            mdi-table-row-plus-after
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span>insert new</span>
                            </v-tooltip>

                            <v-tooltip bottom>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
                                        :disabled="freeze"
                                        icon
                                        @click="copyConfiguration(index)"
                                        v-bind="attrs"
                                        v-on="on"
                                    >
                                        <v-icon>
                                            mdi-content-copy
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span>copy</span>
                            </v-tooltip>

                            <v-tooltip bottom>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
                                        :disabled="freeze"
                                        icon
                                        @click="removeConfiguration(index)"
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
                        <div
                            :style="{ width: configWidth + 'px' }"
                            :offset_="0"
                        >
                            <meta-pipeline-config
                                :canvasWidth="configWidth"
                                :configParamValueInfo="
                                    paramValueInfo[index]
                                "
                                :configIndex="index"
                                :metaNodeNames="metaNodeIds"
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
                            :canvasWidth="configWidth"
                            @add="addConfiguration()"
                        />
                    </v-col>
                </v-row>
            </div>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import MetaPipelineConfig from "./overviewView/MetaPipelineConfig.vue";
import MetaPipelineVisualizer from "./overviewView/MetaPipelineVisualizer.vue";
import AddNewConfig from "./overviewView/AddNewConfig.vue";
@Component({
    name: "pipeline-config-overview",
    components: {
        MetaPipelineConfig,
        MetaPipelineVisualizer,
        AddNewConfig,
    },
})
export default class PipelineConfigOverview extends Vue {
    private configWidth = 0;
    private configurations = 0;

    @Prop()
    private viewWidth!: number;
    @Prop()
    private noConfigs!: number;

    @Prop()
    private metaNodeIds!: string[];
    @Prop()
    private configurationsPerConfig!: number[];

    @Prop()
    private totalConfigurations!: number;

    @Prop()
    private paramValueInfo!: any[];

    @Prop()
    private freeze!: boolean;

    mounted(): void {
        Vue.nextTick(() => {
            this.configurations = this.noConfigs;
            this.configWidth = this.getWidth();
        });
    }

    created() {
        window.addEventListener("resize", this.onResize);
    }
    destroyed() {
        window.removeEventListener("resize", this.onResize);
    }

    onResize(): void {
        this.configWidth = this.getWidth();
    }

    getWidth(): number {
        var summedWidth = 0;
        var w = document.getElementById("pipeline")?.scrollWidth;
        if (w != undefined) {
            summedWidth += w;
        }
        return summedWidth;
    }

    insertConfiguration(previousIndex: number): void {
        if (!this.freeze) {
            this.configurations += 1;
            this.$emit("insert", previousIndex);
        }
    }

    copyConfiguration(index: number): void {
        if (!this.freeze) {
            this.configurations += 1;
            this.$emit("copy", index);
        }
    }
    addConfiguration(): void {
        if (!this.freeze) {
            this.configurations += 1;
            this.configWidth = this.getWidth();
            this.$emit("addConfig");
        }
    }
    removeConfiguration(index: number): void {
        if (!this.freeze) {
            this.configurations -= 1;
            this.$emit("remove", index);
        }
    }

    onMetaNodeCard(metaNodeId: string): void {
        this.$emit("metaNodeCardClicked", metaNodeId, this.configurations);
    }

    instancesText(num: number): string {
        if (num != 1) {
            return " instances";
        } else {
            return " instance";
        }
    }
}
</script>
<style>
.outer-wrapper {
    min-width: none;
}

.wrapper {
    min-width: none;
}

.indent-col {
    display: inline-block;
    width: 5%;
    max-width: 10%;
}

.inline-col {
    display: inline-block;
    width: 5%;
}

.indent-col .indent {
    width: fit-content;
    display: block;
    color: rgb(54, 133, 252);
    margin-left: auto;
    margin-right: auto;
}

.indent-col .indent2 {
    width: fit-content;
    margin-left: auto;
    margin-right: auto;
}

.horizontal-scroll {
    bottom: 0px;

    width: 100%;
    white-space: nowrap;
}

.no-margin {
    max-width: none;
}
</style>