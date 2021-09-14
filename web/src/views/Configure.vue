<template>
    <v-container>
        <v-btn @click="testGetRow">
        </v-btn>

        <v-btn @click="testFilter">
            test filter
        </v-btn>
        <heatmap 
        :dataFrame="dataFrame"
        :xAxisColumn="'a'"
        :yAxisColumn="'b'"
        :metric="'metric'"
        :remainderConfig="remainderConfig"/>
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component } from "vue-property-decorator";
import { IPlot, DataFrameEntry, getRows, DataFrameRow, filter_for_remainder_config } from "../data/Plot";
import * as api from "../data/api";
import { getSimpleExampleDataFrame } from "../data/ExampleDataFrames";
import Heatmap from "../components/Heatmap.vue"
@Component({
    name: "Configure",
    components: {Heatmap},
})
export default class Configure extends Vue {
    // test
    private remainderConfig = [
            {
                column: "x",
                value: 3
            },
            {
                column: "y",
                value: 4
            }
        ]

    private dataFrame: api.DataFrame = getSimpleExampleDataFrame();



    private testGetRow(): void {
        this.dataFrame = getSimpleExampleDataFrame()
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
        let something = getRows(this.dataFrame, ["a", "b"], ["metric"], remaindingConfig)
        console.log(something)


        for (let row of something) {
            console.log(row.keys.entries["metric"].value)
        }

    }

    private testFilter(): void {
        this.dataFrame = getSimpleExampleDataFrame()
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
        let something = filter_for_remainder_config(this.dataFrame, ["a", "b"], ["metric"], remaindingConfig)
        console.log("FILTERED")
        console.log(something)
        console.log("FILTERED")

        for (let row of something.data) {
            console.log(row)
        }


        

    }

}
</script>