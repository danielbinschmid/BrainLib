<template>
    <div>
        <v-hover v-slot="{ hover }">
            <v-btn v-if="!folded" @click="fold()"
                class="meta-pipeline-configuration"
                :style="{ height: '50px'}">   
                <v-row>
                        <v-col v-for="i in no_arrows" :key="i">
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
                        <v-col v-for="i in no_arrows" :key="i">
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
            <canvas-pipeline-overview :canvasWidth="canvasWidth" class="canvas"
            :param_values_info_config_specific="config_param_value_info"
            :config_index="config_index"/>
            <v-row>
                <v-col>
                </v-col>
            </v-row>

            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold()" :style="{width: '100%'}">
                    <v-row>
                        <v-col v-for="i in no_arrows" :key="i">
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
import { mdiChevronUp } from '@mdi/js';
import CanvasPipelineOverview from "./CanvasPipelineOverview.vue";
@Component({
    name: "meta-pipeline-config",
    components:  {
        CanvasPipelineOverview,
    },
})
export default class MetaPipelineConfig extends Vue {
    private no_arrows = 20;

    @Prop()
    private num2! : number

    @Prop()
    private offset_!: number

    @Prop()
    private canvasWidth!: number;

    @Prop()
    private config_param_value_info!: any[];

    @Prop()
    private config_index!: number;

    private folded = false
    
    fold(): void {
        this.folded = !this.folded;
        console.log(this.num2);
    }

}
</script>

<style>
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

}
</style>