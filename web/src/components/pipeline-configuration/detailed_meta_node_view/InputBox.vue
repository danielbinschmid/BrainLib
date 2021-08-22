<template>
    <v-container>
        <v-text-field
            :label="param_type"
            filled
            dense
            prepend-icon="mdi-checkbox-blank-circle-outline"
        ></v-text-field>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { mdiPowerOn } from '@mdi/js';
@Component({
    name: "input-box",
    components:  {},
})

export default class InputBox extends Vue {
    @Prop()
    private param_type!: string;
}
</script>
