<template>
    <div>
        <v-card v-if="!folded" @click="fold()"
            class="meta-node-configuration"
            :style="{ height: '50px'}">   
            <v-icon class="fold-symbol">
                mdi-arrow-down
            </v-icon>   
            <div class="fold-symbol-bottom">
                <v-icon>
                    mdi-arrow-up
                </v-icon>    
            </div>      
        </v-card>
        
        <v-card v-if="folded"
            class="meta-node-configuration">   
            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold2()" :style="{width: '100%'}">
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
            <v-row>
                <v-col v-for="(param_id, index) in param_ids" :key="param_id">
                   <!--
                    -->
                    <v-card class="input-box-handler">
                        <v-card-title>
                            {{param_id}}
                        </v-card-title>
                        <input-box-handler
                        :no_values="param_values[index]" 
                        :param_id="param_id"
                        :param_type="param_types[index]"
                        @new_value="newValue($event, index)"/>
                    </v-card>
                </v-col>
            </v-row>
            <v-row>
                <v-col>
                </v-col>
            </v-row>

            <v-hover v-slot="{ hover }">
                <v-btn class="fold-symbol2" @click="fold2()" :style="{width: '100%'}">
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
import { mdiCheckboxBlankCircleOutline } from '@mdi/js'; 
import InputBoxHandler from "./InputBoxHandler.vue";
import { mdiChevronUp } from '@mdi/js';

@Component({
    name: "meta-node-config",
    components:  {InputBoxHandler},
})
export default class MetaNodeConfig extends Vue {
    private x_offsets!: number[];
    private param_ids = ["var1", "var2", "var3", "var4", "var5", "var6", "var7"]
    private param_types = ["string", "int", "float", "List[str]", "List[int]", "List[float]", "okay"]
    private param_values = [1,1,1,1,1,1,1]
    private folded = false;
    private debug_folded = false;
    private container_width = 1000;
    private no_arrows = 20;
    mounted(): void {
        this.$emit("yo", 3)
    }
    fold(): void {
        if (!this.debug_folded){
            this.folded = !this.folded;
        }else{
            this.debug_folded = false;
        }
        
        this.$emit("folded", this.folded);
        console.log("fold1");
    }

    fold2(): void {
        this.folded = !this.folded;
        this.debug_folded = true;
        console.log("fold2");
        this.$emit("folded", this.folded);
    }

    newValue(no_values: number, index: number): void {
        this.param_values[index] = no_values;
        console.log(this.param_values);
    }

}
</script>

<style scoped>
.meta-node-configuration{
    position: relative;
    min-width: none;
    display: inline-block;
    width:100%;
}

.fold-symbol {
    margin: auto;
    margin-left: auto;
    margin-right: auto;
}

.fold-symbol2 {
    left: 0%;
}

.meta-node-configuration .fold-symbol-bottom {
    position: absolute;
    left: 50%;
    bottom: 0;
}

.input-box-handler {
    border: blue;
}

.width30 {
    max-width: 30%;
}
</style>