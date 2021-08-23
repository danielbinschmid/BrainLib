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
@Component({
    name: "meta-pipeline-config",
})
export default class MetaPipelineConfig extends Vue {
    private no_arrows = 20;

    @Prop()
    private num2! : number

    @Prop()
    private offset_!: number

    private folded = false

    mounted(): void {
        this.$emit("yo", 3)
    }
    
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
</style>