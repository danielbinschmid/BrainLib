<template>
    <div>
        <v-hover v-slot="{ hover }">
            <v-btn v-if="!folded" @click="fold()"
                class="meta-pipeline-configuration"
                :style="{ height: '60px'}">   
                <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon 
                            :large="hover? true : false">
                                mdi-chevron-down
                            </v-icon>  
                            <v-icon 
                            :large="hover? true : false">
                                mdi-chevron-up
                            </v-icon>  
                        </v-col>
                </v-row>  
            </v-btn>
        </v-hover>
        
        <v-card v-if="folded"
            class="meta-pipeline-configuration">   
            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold()" :style="{width: '100%'}">
                    <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon 
                            color="blue"
                            :large="hover? true : false">
                                mdi-chevron-down
                            </v-icon>  
                        </v-col>
                    </v-row>
                    
                </v-btn>
            </v-hover>
            <v-row>
                <v-col>
                </v-col>
            </v-row>
            <!-- Insert here what is inside
            -->
            <!--  <canvas id="canvas" :width="canvasWidth" height="500" /> -->
            <canvas-pipeline-overview :canvasWidth="canvasWidth" 
            class="canvas"
            :style="{height: this.canvasHeight + 'px'}"
            :paramValuesInfoConfigSpecific="configParamValueInfo"
            :configIndex="configIndex"
            :metaNodeNames="metaNodeNames"/>

            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold()" :style="{width: '100%'}">
                    <v-row>
                        <v-col v-for="i in noArrows" :key="i">
                            <v-icon 
                            color="blue"
                            :large="hover? true : false">
                                mdi-chevron-up
                            </v-icon>  
                        </v-col>
                    </v-row>
                    
                </v-btn>
            </v-hover>
        </v-card>
        
    </div>
</template>



<script lang="ts">
import Vue from "vue";
import Component from "vue-class-component";
import { Prop } from "vue-property-decorator";
import CanvasPipelineOverview from "./CanvasPipelineOverview.vue";
@Component({
    name: "meta-pipeline-config",
    components:  {
        CanvasPipelineOverview,
    },
})
export default class MetaPipelineConfig extends Vue {
    private noArrows = 4;

    @Prop()
    private offset_!: number

    @Prop()
    private canvasWidth!: number;

    @Prop()
    private configParamValueInfo!: any[];

    @Prop()
    private configIndex!: number;

    @Prop()
    private metaNodeNames!: string[];

    private folded = false

    private canvasHeight = 200;
    created() {
        window.addEventListener("resize", this.onResize);
    }
    destroyed() {
        window.removeEventListener("resize", this.onResize);
    }

    onResize() {
        this.folded = false;
    }
    fold(): void {
        this.folded = !this.folded;
    }

}
</script>

<style scoped>
.meta-pipeline-configuration{
    min-width: none;
    display: inline-block;
    position: relative;
    width:100%;
}

.fold-symbol {
    margin: auto;
    left: 50%;
}
.meta-pipeline-configuration .fold-symbol-bottom {
    position: absolute;
    left: 50%;
    bottom: 0;
}

.canvas {
    margin-left: 0%;
    margin-right: 0%;
    padding-left: 0%;
    padding-right: 0%;
    margin-top: 0%;
    margin-bottom: 0%;
    padding-top: 0%;
    padding-bottom: 0%;

}
</style>