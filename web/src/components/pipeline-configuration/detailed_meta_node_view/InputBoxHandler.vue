<template>
    <v-container>
        <v-row v-for="(value, index) in values" :key="value + index + param_id">
            <input-box :param_type="param_type" :value="value"
            @changed_value="onChangedValue(index, $event)"/>
        </v-row>
        <v-row :style="{margin:'0px'}">
            <v-col>
            </v-col> 
        </v-row>
        <v-row :style="{margin:'0px'}">
            <v-btn @click="onAddDefault()">
                Add
            </v-btn>
            <v-btn @click="onRemove()">
                Remove last
            </v-btn>
        </v-row>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { mdiPowerOn } from '@mdi/js';
import InputBox from "./InputBox.vue";
import {ConfigType } from '@/data/AdapterData'
import {ParamValue} from '@/data/ConfigData'
@Component({
    name: "input-box-handler",
    components:  {InputBox},
})

export default class InputBoxHandler extends Vue {
    @Prop()
    private no_values!: number;

    @Prop()
    private param_id!: string;

    @Prop()
    private param_type!: ConfigType;

    @Prop()
    private values!: string[]

    onAddDefault(): void {
        switch(this.param_type) { 
            case ConfigType.INT: { 
                this.$emit("addedValue", "0");
                break; 
            } 
            case ConfigType.FLOAT: {
                this.$emit("addedValue", "0.0");
                break;
            } 
            case ConfigType.STRING: { 
                this.$emit("addedValue", "default");
                break;
            } 
            case ConfigType.BOOL: { 
                this.$emit("addedValue", "T");
                break; 
            } 
            default: { 
                this.$emit("addedValue", "");
                break; 
            } 
        }    
    }

    onChangedValue(index: number, value: string): void {
        this.$emit("changedValue", {index: index, value: value});
    }
    onRemove(): void {
        if (this.values.length > 1) {
            this.$emit("removeLastValue");
        }
        
    }
}
</script>