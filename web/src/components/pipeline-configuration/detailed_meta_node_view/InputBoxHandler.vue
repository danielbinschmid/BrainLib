<template>
    <v-container>
        <v-row v-for="(value, index) in values" :key="value + index + param_id">
            <input-box :param_type="param_type" :value="value"/>
        </v-row>
        <v-row :style="{margin:'0px'}">
            <v-col>
            </v-col> 
        </v-row>
        <v-row :style="{margin:'0px'}">
            <v-btn @click="onAdd()">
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
    private param_type!: string;

    @Prop()
    private values!: string[]

    onAdd(): void {
        this.$emit("addedValue", "new value");
    }

    onRemove(): void {
        if (this.values.length > 1) {
            this.$emit("removeLastValue");
        }
        
    }
}
</script>