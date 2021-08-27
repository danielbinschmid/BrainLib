<template>
    <v-container>
        <div class="horizontal-scroll">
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
            </v-row>
            
            <v-row>
                <v-col>
                    <v-divider id="divider"></v-divider>
                </v-col>
            </v-row>
            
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
                        {{configurations_per_config[index] + " instances"}}
                    </div>
                </v-col>
                <v-col class="inline-col">
                    <div :style="{ width: config_width + 'px'}" :offset_="0">
                        <meta-pipeline-config :canvasWidth="config_width" 
                        :config_param_value_info="param_value_info[index]"
                        :config_index="index"/>
                    </div>
                </v-col>
                
            </v-row>
            <v-row>
                <v-col>
                    <v-divider id="divider"></v-divider>
                </v-col>
            </v-row>
        </div>
        <v-row v-for="x in 2" :key="x">
            <v-col>
            </v-col>
        </v-row> 
        <!--
        Button to add new config
        -->
        <v-btn @click="addConfiguration()">
            Add configuration
        </v-btn>

        <!--
        Button to remove last config
        -->
        <v-btn @click="removeLastConfiguration()">
            Remove last configuration
        </v-btn>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop } from "vue-property-decorator";
import MetaPipelineConfig from "./overview_view/MetaPipelineConfig.vue";
import MetaPipelineVisualizer from "./overview_view/MetaPipelineVisualizer.vue";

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
            console.log(summed_width);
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
        console.log("propagated back to overview. Clicked " + meta_node_id);
        this.$emit("meta_node_card_clicked", meta_node_id, this.configurations);
    }
}
</script>
<style>
.indent-col {
    display: inline-block;
    width: 5%;
    max-width: 10%;
}

.inline-col {
    display: inline-block;
    width: 5%; /* For some reason this line is essential, no clue why */

}

.indent-col .indent {
    display: inline-block;
    color: rgb(54, 133, 252);
}



.horizontal-scroll {
    overflow-x: auto;
    overflow-y: hidden;
    width: 100%;
    white-space: nowrap;
}
</style>