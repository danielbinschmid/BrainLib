<template>
    <v-container class="no-margin">
        <div class="outer-wrapper">
            <div class="wrapper" :style="{ width: view_width + 'vw' }">
                <v-row no-gutters>
                    <v-col class="indent-col"> </v-col>
                    <v-col class="inline-col">
                        <meta-pipeline-visualizer
                            id="pipeline"
                            :meta_node_names="meta_node_ids"
                            @meta_node_card_pressed="onMetaNodeCard"
                        />
                    </v-col>
                </v-row>

                <!--
                        configuration columns
                    -->
                <v-row v-for="(x, index) in no_configs" :key="index + 'id'">
                    <v-col class="indent-col">
                        <v-divider> </v-divider>
                        <div class="indent">
                            {{
                                configurations_per_config[index] +
                                instancesText(configurations_per_config[index])
                            }}
                        </div>
                        <div class="indent">
                            <v-tooltip bottom>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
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
                                        icon
                                        @click="copyConfiguration(index)"
                                        v-bind="attrs"
                                        v-on="on"
                                    >
                                        <v-icon>
                                            mdi-sticker-plus-outline
                                        </v-icon>
                                    </v-btn>
                                </template>
                                <span>copy</span>
                            </v-tooltip>

                            <v-tooltip bottom>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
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
                            :style="{ width: config_width + 'px' }"
                            :offset_="0"
                        >
                            <meta-pipeline-config
                                :canvasWidth="config_width"
                                :config_param_value_info="
                                    param_value_info[index]
                                "
                                :config_index="index"
                                :meta_node_names="meta_node_ids"
                            />
                        </div>
                    </v-col>
                </v-row>

                <v-row>
                    <v-col class="indent-col">
                        <v-divider> </v-divider>
                        <div class="indent">
                            <v-tooltip bottom>
                                <template v-slot:activator="{ on, attrs }">
                                    <v-btn
                                        icon
                                        @click="onRun()"
                                        v-bind="attrs"
                                        v-on="on"
                                    >
                                        <v-icon large> mdi-play </v-icon>
                                    </v-btn>
                                </template>
                                <span>{{ "execute configuration" }}</span>
                            </v-tooltip>
                        </div>
                    </v-col>
                    <v-col class="inline-col">
                        <add-new-config
                            :canvasWidth="config_width"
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
import { Component, Prop } from "vue-property-decorator";
import MetaPipelineConfig from "./overview_view/MetaPipelineConfig.vue";
import MetaPipelineVisualizer from "./overview_view/MetaPipelineVisualizer.vue";
import AddNewConfig from "./overview_view/AddNewConfig.vue";
@Component({
    name: "pipeline-config-overview",
    components: {
        MetaPipelineConfig,
        MetaPipelineVisualizer,
        AddNewConfig,
    },
})
export default class PipelineConfigOverview extends Vue {
    private config_width = 0;
    private configurations = 0;

    @Prop()
    private view_width!: number;
    @Prop()
    private no_configs!: number;

    @Prop()
    private meta_node_ids!: string[];
    @Prop()
    private configurations_per_config!: number[];

    @Prop()
    private param_value_info!: any[];

    @Prop()
    private freeze!: boolean;

    mounted(): void {
        Vue.nextTick(() => {
            this.configurations = this.no_configs;
            this.config_width = this.getWidth();
        });
    }

    created() {
        window.addEventListener("resize", this.onResize);
    }
    destroyed() {
        window.removeEventListener("resize", this.onResize);
    }

    onResize(): void {
        this.config_width = this.getWidth();
    }

    getWidth(): number {
        var summed_width = 0;
        var w = document.getElementById("pipeline")?.scrollWidth;
        if (w != undefined) {
            summed_width += w;
        } else {
            console.log("MetaPipelineVisualizer client width is undefined");
        }
        return summed_width;
    }

    insertConfiguration(previous_index: number): void {
        if (!this.freeze) {
            this.configurations += 1;
            this.$emit("insert", previous_index);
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
            this.config_width = this.getWidth();
            this.$emit("add_config");
        }
    }
    removeConfiguration(index: number): void {
        if (!this.freeze) {
            this.configurations -= 1;
            this.$emit("remove", index);
        }
    }

    onMetaNodeCard(meta_node_id: string): void {
        this.$emit("meta_node_card_clicked", meta_node_id, this.configurations);
    }

    instancesText(num: number): string {
        if (num != 1) {
            return " instances";
        } else {
            return " instance";
        }
    }

    onRun(): void {
        if (!this.freeze) {
            console.log("erunn");
            this.$emit("execute");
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