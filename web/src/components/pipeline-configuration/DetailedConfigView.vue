<template>
    <v-container class="no-margin">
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
            <v-row v-for="(no, index) in no_configs" :key="index + 'id'" 
            no-gutters>  
                
                <v-col class="col">
                    <div :style="{width : config_param_width + 'px'}">
                        <v-divider id="divider"
                        class="divider"></v-divider>
                    </div>
                    <div :style="{width : config_param_width + 'px'}">
                        <meta-node-config
                        :param_ids="param_ids"
                        :param_types="param_types"
                        :param_default_values="default_param_values"
                        :values_for_params="values_for_params_for_configs[index]"
                        @addValue="addValue(...$event, index)"
                        @changedValue="changedValue(...$event, index)"
                        @removeLastValue="removeLastValue($event, index)"/>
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
import { ConfigType } from '@/data/AdapterData'
import {ParamValue} from '@/data/ConfigData';
@Component({
    name: "detailed-config-view",
    components:  {
        MetaNodeConfig
    },
})


export default class DetailedConfigView extends Vue {
    private config_param_width = 0;
    private param_proportion = 0.3;

    @Prop()
    private param_ids!: string[]

    @Prop()
    private param_types!: ConfigType[]

    @Prop()
    private default_param_values!: string[]

    @Prop() 
    private no_configs!: number;

    @Prop()
    private meta_node_id!: string;

    @Prop()
    private meta_node_index!: number;

    @Prop()
    private values_for_params_for_configs!: any[]

    getWidth(): number {
        var summed_width = Math.ceil(this.param_ids.length * this.param_proportion * window.innerWidth);
        if (summed_width > window.innerWidth) {
            return summed_width;
        }else{
            return window.innerWidth;
        }
        
    }

    mounted(): void {
        this.$nextTick(() => {
            this.config_param_width = this.getWidth();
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

    addValue(param_index: number, new_value: string, config_index: number): void {
        this.$emit("addValue", param_index, config_index, this.meta_node_index, new_value);
    }

    changedValue(param_index: number, new_value: ParamValue, config_index: number){
        this.$emit("changedValue", param_index, config_index, this.meta_node_index, new_value);
    }

    removeLastValue(param_index: number, config_index: number): void {
        this.$emit("removeLastValue", param_index, config_index, this.meta_node_index);
    }
}
</script>

<style>
.no-margin{
    max-width: none;
}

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
    overflow-y: auto;
    width: 100%;
    white-space: nowrap;
    max-height: calc(100vh - 500px);
}

.col {
    display: inline-block;
    width: 5%; /* For some reason this line is essential, no clue why */

}

.divider {
    color: blue;
}

</style>