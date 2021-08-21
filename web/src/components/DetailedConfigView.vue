<template>
    <v-container>
        <v-card class="title-card">
            <v-card-title class="justify-center">
                {{meta_node_id}}
            </v-card-title>
        </v-card>
        <div class="horizontal">
            <v-row v-for="x in 1" :key="x">
                <v-col>
                </v-col>
            </v-row> 
            <v-row>
                <v-col>
                    <v-divider></v-divider>
                </v-col>
            </v-row>
            <v-row>
                <div class="config-param"
                v-for="(offset, index) in x_offsets" :key="offset">
                    <config-param-visualizer :id="param_ids[index]" :type="param_types[index]" :offset="offset"/>                    
                </div>
            </v-row>
            
            <v-row v-for="x in 2" :key="x">
                <v-col>
                </v-col>
            </v-row> 
            <v-row>
                <v-col>
                    <v-divider id="divider"></v-divider>
                </v-col>
            </v-row>
            <v-row v-for="config in no_configs" :key="config">  
                <v-col>
                    <div>
                        <meta-node-config :width_="canvaswidth"/>
                    </div>
                </v-col>
            </v-row>
            <v-row>
                <v-col>
                    <v-divider></v-divider>
                </v-col>
            </v-row>
        </div>
        <v-row v-for="x in 2" :key="x">
            <v-col>
            </v-col>
        </v-row> 
        <v-row>  
            <v-btn @click="goBack()">
                 back
            </v-btn>
        </v-row>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import MetaNodeConfig from "./MetaNodeConfig.vue";
import ConfigParamVisualizer from "./ConfigParamVisualizer.vue"

@Component({
    name: "detailed-config-view",
    components:  {
        MetaNodeConfig,
        ConfigParamVisualizer
    },
})


export default class DetailedConfigView extends Vue {
    private detailled_view = false; 
    private canvaswidth = 0;
    private x_offset!: number;
    private no_param_on_screen = 6;
    private x_offsets = [0];
    private param_ids = ["var1", "var2", "var3", "var4", "var5", "var6"]
    private param_types = ["string", "int", "float", "List[str]", "List[int]", "List[float]"]
    private default_param_values = ["bsc", "6", "0.6", "[mane, immer, ready]", "[6,6,8]", "[0.5, 0.8, 0.6]"]

    @Prop() 
    private no_configs!: number;

    @Prop()
    private meta_node_id!: string;

    @Watch("canvaswidth")
    doSome(): void {
        this.updateOffset();
    }

    updateOffset(): void {
        this.x_offset = this.canvaswidth / (this.no_param_on_screen + 1);
        let i = 0;
        for (var param_id of this.param_ids){
            this.x_offsets[i] = (i + 1) * this.x_offset; 
            i += 1;
        }
    }

    mounted(): void {
        this.$nextTick(() => {
            let w = document.getElementById("divider")?.clientWidth;
            if (w != undefined) {
                this.canvaswidth = w;
            }else{
                console.log("warning: no canvas detected");
            }
            this.updateOffset();
        })
    }

    created(): void {
        window.addEventListener("resize", this.onResize);
    }
    destroyed(): void {
        window.removeEventListener("resize", this.onResize);
    }

    onResize(): void {
        this.canvaswidth = window.innerWidth;
    }
    goBack(): void {
        this.$emit("goBack", true);
    }
}
</script>

<style scoped>
.title-card{
    margin-left: auto;
    margin-right: auto;
    max-width: 20%;
}

.config-param{
    display:inline-block;
    position: absolute;
    left: 0px;
}

.horizontal{
    overflow-x: auto;
    overflow-y: hidden;
    width: 100%;
    white-space: nowrap;
}
</style>