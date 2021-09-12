<template>
    <v-container>
        <v-btn @click="testGetRow">
        </v-btn>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import { IPlot, DataFrameEntry, getRows, DataFrameRow } from "../data/Plot";
import * as api from "../data/api";
import { getSimpleExampleDataFrame } from "../data/ExampleDataFrames";

@Component({
    name: "Configure",
    components: {},
})
export default class Configure extends Vue {
    // test
    private testGetRow(): void {
        let dataFrame = getSimpleExampleDataFrame()
        let remaindingConfig = [
            {
                column: "x",
                value: 3
            },
            {
                column: "y",
                value: 4
            }
        ]
        let something = getRows(dataFrame, ["a", "b"], ["metric"], remaindingConfig)
        console.log(something)

    }

}
</script>