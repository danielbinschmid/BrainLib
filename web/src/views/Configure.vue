<template>
    <v-container>
        <div class="horizontal-scroll">
            <div v-for="(element, index) in meta_node_names" 
                :key="index" 
                class="horizontal-element"
                :id= "element"
            >
            <!--
                for each meta node
            -->

                <!--
                    arrow to next meta node card
                -->
                <div
                    class="horizontal-element m-3"
                    :id= "element + '-arrow'"
                >
                    <v-icon v-if="index != 0">
                        mdi-arrow-right
                    </v-icon>
                </div>

                <div
                    class="horizontal-element-inline"
                    :id= "element + '-meta_node'"
                >
                <!--
                    meta node card
                -->
                    <v-card class="meta-node">
                        <v-card-text>
                            {{ element }}
                        </v-card-text>
                    </v-card>
                </div>
                

            </div>
            <!--
                    configuration columns
                -->
                <v-row v-for="x in configurations" :key="x" 
                no-gutters
                >
                    <v-col>
                        <div :style="{ width: config_width + 'px'}">
                            <meta-pipeline-config />
                        </div>
                    </v-col>
                </v-row>
        </div>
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
import { Component } from "vue-property-decorator";
import MetaPipelineConfig from "../components/MetaPipelineConfig.vue";

@Component({
    name: "Configure",
    components:  {
        MetaPipelineConfig,
    },
})


export default class Configure extends Vue {
    private configurations = 0;
    private configuration_folded: boolean[] = []
    private config_width = 0;
    meta_node_names: string[] = [
        "Hello1",
        "world2",
        "Hello",
        "yo"
    ]

    mounted(): void {
        Vue.nextTick(() => {
            this.config_width = this.getWidth();
            
        })
    }

    created() {
        window.addEventListener("resize", this.updateConfigWidth);
    }
    destroyed() {
        window.removeEventListener("resize", this.updateConfigWidth);
    }

    updateConfigWidth(): void {
        this.config_width = this.getWidth()
    }

    getWidth(): number {
        var summed_width = 0
        for (var name_ of this.meta_node_names) {
            var w =  document.getElementById(name_)?.clientWidth;
            if (w != undefined) {
                summed_width += w;
            }
        }
        console.log(summed_width);
        return summed_width;
    }

    addConfiguration(): void {
        this.configurations += 1;
        this.config_width = this.getWidth();

    }

    removeLastConfiguration(): void {
        if (this.configurations > 0) {
            this.configurations -= 1;
        }
    }
}
</script>
<style>
.meta-node {
    border: 2px solid blue !important;
}
.horizontal-element {
    display: inline-block;
    width: 30%;
}
.horizontal-element .horizontal-element-inline {
    width: 50%;
    display: inline-block;
}

.horizontal-scroll {
    overflow-x: auto;
    overflow-y: hidden;
    width: 100%;
    white-space: nowrap;
}
</style>