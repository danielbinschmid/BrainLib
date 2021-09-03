<template>
    <v-container class="no-margin">
        <div class="outer-wrapper">
            <div class="wrapper" :style="{width: view_width + 'vw'}">
                <v-row
                no-gutters>
                    <v-col class="indent-col">
                    </v-col>
                    <v-col class="inline-col">
                        <meta-pipeline-visualizer 
                        id="pipeline"
                        :meta_node_names="meta_node_ids"
                        @meta_node_card_pressed="onMetaNodeCard"/>
                    </v-col>  
                    <v-col class="indent-col">
                    </v-col>
                </v-row>
                
                <v-row>
                    <v-col>
                        <v-divider id="divider"></v-divider>
                    </v-col>
                </v-row>
                
                <div class="vertical-scroll-outer">
                    <div class="vertical-scroll-inner">
                    <!--
                        configuration columns
                    -->
                    <v-row>
                        <v-col>
                        </v-col>
                    </v-row>
                    <v-row v-for="(x, index) in no_configs" :key="index + 'id'"
                    no-gutters>
                        <v-col class="indent-col">
                            <div class="indent">
                                {{configurations_per_config[index] + instancesText(configurations_per_config[index])}}
                            </div>
                            <v-divider>
                            </v-divider>
                            <div class="indent">
                                    <v-btn icon @click="addConfiguration()">
                                        <v-icon>
                                        mdi-table-row-plus-after
                                        </v-icon>
                                    </v-btn>
                                    <v-btn icon @click="addConfiguration()">
                                        <v-icon>
                                        mdi-sticker-plus-outline
                                        </v-icon>
                                    </v-btn>
                                    <v-btn icon @click="removeLastConfiguration()">
                                        <v-icon>
                                            mdi-close-outline
                                        </v-icon>
                                    </v-btn>
                            </div>
                        </v-col>
                        <v-col class="inline-col">
                            <div :style="{ width: config_width + 'px'}" :offset_="0">
                                <meta-pipeline-config :canvasWidth="config_width" 
                                :config_param_value_info="param_value_info[index]"
                                :config_index="index"
                                :meta_node_names="meta_node_ids"/>
                            </div>
                        </v-col>
                        <v-col class="indent-col">
                            <div class="indent">
                            </div>
                        </v-col>
                    </v-row>
                    </div>
                </div>
                <v-row>
                    <v-col>
                        <v-divider id="divider"></v-divider>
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
import { mdiCloseOutline, mdiStickerPlusOutline, mdiTableRowPlusAfter} from '@mdi/js'; 
@Component({
    name: "pipeline-config-overview",
    components:  {
        MetaPipelineConfig,
        MetaPipelineVisualizer
    },
})


export default class PipelineConfigOverview extends Vue {
    private config_width = 0;
    private configurations = 0;

    @Prop()
    private view_width! : number;
    @Prop()
    private no_configs!: number;

    @Prop()
    private meta_node_ids!: string[]; 
    @Prop()
    private configurations_per_config!: number[];

    @Prop()
    private param_value_info!: any[];

    mounted(): void {
        Vue.nextTick(() => {
            this.configurations = this.no_configs;
            this.config_width = this.getWidth();  
        })
    }

    created() {
        window.addEventListener("resize", this.updatePipelineVisualizerWidth);
    }
    destroyed() {
        window.removeEventListener("resize", this.updatePipelineVisualizerWidth);
    }

    updatePipelineVisualizerWidth(): void {
        this.config_width = this.getWidth()
    }

    getWidth(): number {
        var summed_width = 0
        var w = document.getElementById("pipeline")?.scrollWidth;
        if (w != undefined) {
            summed_width += w;
        }else{
            console.log("MetaPipelineVisualizer client width is undefined")
        }
        return summed_width;
    }

    addConfiguration(): void {
        this.configurations += 1;
        this.config_width = this.getWidth();
        this.$emit("add_config");

    }

    removeLastConfiguration(): void {
        if (this.configurations > 0) {
            this.configurations -= 1;
            this.$emit("removeLastConfig");
        }
    }

    onMetaNodeCard(meta_node_id: string): void {
        this.$emit("meta_node_card_clicked", meta_node_id, this.configurations);
    }

    instancesText(num: number): string {
        if (num > 1) {
            return " instances"
        }else {
            return " instance"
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
    height:fit-content;
    margin-top: auto;
    margin-bottom: auto;
    display: inline-block;
    width: 5%;
    max-width: 10%;
}

.inline-col {
    display: inline-block;
    width: 5%; /* For some reason this line is essential, no clue why */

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