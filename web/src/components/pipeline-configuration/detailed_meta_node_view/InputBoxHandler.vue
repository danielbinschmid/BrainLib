<template>
    <v-container>
        <v-row v-for="box in checkboxes" :key="box + param_id">
            <input-box :param_type="param_type"/>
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

    private no_values_private = 0;
    private checkboxes: string[] = [];
    mounted(): void {
        for (var i = 1; i <= this.no_values; i++) {
            this.checkboxes.push("checkbox_" + i);
        }
        this.no_values_private = this.no_values;
    }

    onAdd(): void {
        this.no_values_private += 1;
        this.checkboxes.push("checkbox_" + this.no_values_private);
        this.$emit("new_value", this.no_values_private);
    }

    onRemove(): void {
        if (this.no_values_private > 1) {
            this.no_values_private -= 1;
            this.checkboxes.pop();
            this.$emit("new_value", this.no_values_private);
        }
        
    }
}
</script>