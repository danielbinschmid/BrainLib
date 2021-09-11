<template>
    <div :style="{width: canvasWidth + 'px'}">
        <v-hover v-slot="{ hover }">
            <v-btn v-if="!folded" @click="fold()"
                class="meta-node-configuration"
                :style="{ height: '60px'}">   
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
                        :param_default_value="param_default_values[index]"
                        :values="values_for_params[index]"
                        :freeze="freeze"
                        @addedValue="addValue($event, index)"
                        @changedValue="changedValue($event, index)"
                        @removeLastValue="removeLastValue(index)"/>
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
import {ConfigType } from '@/data/ConfigData';
import {ParamValue} from '@/data/ConfigData';
@Component({
    name: "meta-node-config",
    components:  {InputBoxHandler},
})
export default class MetaNodeConfig extends Vue {
    private x_offsets!: number[];

    @Prop()
    private canvasWidth!: number;

    @Prop()
    private param_ids!: string[]

    @Prop()
    private param_types!: ConfigType[]

    @Prop()
    private param_default_values!: string[]

    @Prop()
    private values_for_params!: any[]

    @Prop()
    private freeze!: boolean;

    private param_values: number[] = []
    private folded = false;
    private container_width = 1000;
    private no_arrows = this.param_ids.length;
    mounted(): void {
        for(var param_id of this.param_ids) {
            this.param_values.push(1);
        }
    }
    fold(): void {
        this.folded = !this.folded;
        this.$emit("folded", this.folded);
    }

    fold2(): void {
        this.folded = !this.folded;
        this.$emit("folded", this.folded);
    }

    addValue(new_value: string, param_index: number ): void {
        if (!this.freeze) {
            this.$emit("addValue", [param_index,new_value]);
        }
        
    }

    changedValue(new_value: ParamValue, param_index: number ): void {
        this.$emit("changedValue", [param_index, new_value]);
    }

    removeLastValue(index: number): void {
        if (!this.freeze) {
            console.log("removing");
            this.$emit("removeLastValue", index);
        }
        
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