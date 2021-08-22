<template>
    <v-container>
        <v-btn @click="goBack()">
            back
        </v-btn>
        <v-card class="title-card">
            <v-card-title class="justify-center">
                {{meta_node_id}}
            </v-card-title>
        </v-card>
        <v-row v-for="i in 2" :key="i">
            <v-col>
            </v-col>
        </v-row>

        <div class="horizontal"
        id="container-width">
            
            <v-row no-gutters>
                <v-col>
                    <div :style="{width : config_param_width + 'px'}">
                        <v-divider id="divider"></v-divider>
                    </div>
                </v-col>
            </v-row>
            <v-row v-for="(config_state, index) in config_states" :key="index + 'id'" 
            no-gutters>  
                
                <v-col class="col">
                    <div :style="{width : config_param_width + 'px'}">
                        <v-divider id="divider"
                        class="divider"></v-divider>
                    </div>
                    <div :style="{width : config_param_width + 'px'}">
                        <meta-node-config @folded="onFoldChange($event, index)"/>
                    </div>
                </v-col>
            </v-row>
            <v-row>
                <v-col>
                    <v-divider></v-divider>
                </v-col>
            </v-row>
        </div>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import MetaNodeConfig from "./detailed_meta_node_view/MetaNodeConfig.vue";
import ConfigParamVisualizer from "./detailed_meta_node_view/ConfigParamVisualizer.vue"

@Component({
    name: "detailed-config-view",
    components:  {
        MetaNodeConfig,
        ConfigParamVisualizer
    },
})


export default class DetailedConfigView extends Vue {
    private config_param_width = 0;
    private param_proportion = 0.3;
    private param_ids = ["var1", "var2", "var3", "var4", "var5", "var6", "var7"]
    private param_types = ["string", "int", "float", "List[str]", "List[int]", "List[float]", "okay"]
    private default_param_values = ["bsc", "6", "0.6", "[mane, immer, ready]", "[6,6,8]", "[0.5, 0.8, 0.6]", ","]
    private config_states: boolean[] = []
    @Prop() 
    private no_configs!: number;

    @Prop()
    private meta_node_id!: string;


    getWidth(): number {
        var summed_width = Math.ceil(this.param_ids.length * this.param_proportion * window.innerWidth);
        return summed_width;
    }

    onFoldChange(folded: boolean, config: number): void {
        this.config_states[config] = folded;
        console.log(this.config_states)
    }
    mounted(): void {
        this.$nextTick(() => {
            this.config_param_width = this.getWidth();
            this.config_states = []
            for (var x = 0; x < this.no_configs; x++ ){
                this.config_states[x] = false;
            }
        })
    }

    created(): void {
        window.addEventListener("resize", this.onResize);
    }
    destroyed(): void {
        window.removeEventListener("resize", this.onResize);
    }

    onResize(): void {
        this.config_param_width = this.getWidth();
    }
    goBack(): void {
        this.$emit("goBack", true);
    }
}
</script>

<style>
.title-card{
    margin-left: auto;
    margin-right: auto;
    max-width: 20%;
}

.config-param{
    display:inline-block;
    position: relative;
}

.horizontal{
    overflow-x: auto;
    overflow-y: hidden;
    width: 100%;
    white-space: nowrap;
}

.col {
    display: inline-block;
    width: 5%; /* For some reason this line is essential, no clue why */

}

.divider {
    color: blue;
}

</style>